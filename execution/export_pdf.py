#!/usr/bin/env python3
"""
Export HTML file to PDF using Chrome DevTools Protocol (CDP).
Uses Chrome headless with a custom user data dir to avoid permission issues.
"""

import subprocess
import json
import time
import base64
import sys
import os
import tempfile
import urllib.parse
import struct
import hashlib

def find_chrome():
    paths = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Google Chrome 2.app/Contents/MacOS/Google Chrome",
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return None

def websocket_handshake(sock, host, path):
    """Perform WebSocket handshake manually."""
    key = base64.b64encode(os.urandom(16)).decode()
    request = (
        f"GET {path} HTTP/1.1\r\n"
        f"Host: {host}\r\n"
        f"Upgrade: websocket\r\n"
        f"Connection: Upgrade\r\n"
        f"Sec-WebSocket-Key: {key}\r\n"
        f"Sec-WebSocket-Version: 13\r\n"
        f"\r\n"
    )
    sock.sendall(request.encode())
    response = b""
    while b"\r\n\r\n" not in response:
        response += sock.recv(4096)
    return b"101" in response.split(b"\r\n")[0]

def ws_send(sock, message):
    """Send a WebSocket text frame."""
    data = message.encode("utf-8")
    frame = bytearray()
    frame.append(0x81)  # FIN + text opcode
    mask_key = os.urandom(4)
    length = len(data)
    if length < 126:
        frame.append(0x80 | length)
    elif length < 65536:
        frame.append(0x80 | 126)
        frame.extend(struct.pack(">H", length))
    else:
        frame.append(0x80 | 127)
        frame.extend(struct.pack(">Q", length))
    frame.extend(mask_key)
    masked = bytearray(b ^ mask_key[i % 4] for i, b in enumerate(data))
    frame.extend(masked)
    sock.sendall(frame)

def ws_recv(sock):
    """Receive a WebSocket frame and return the payload."""
    header = sock.recv(2)
    if len(header) < 2:
        return ""
    opcode = header[0] & 0x0f
    masked = bool(header[1] & 0x80)
    length = header[1] & 0x7f
    
    if length == 126:
        length = struct.unpack(">H", sock.recv(2))[0]
    elif length == 127:
        length = struct.unpack(">Q", sock.recv(8))[0]
    
    if masked:
        mask = sock.recv(4)
    
    payload = bytearray()
    while len(payload) < length:
        chunk = sock.recv(min(65536, length - len(payload)))
        if not chunk:
            break
        payload.extend(chunk)
    
    if masked:
        payload = bytearray(b ^ mask[i % 4] for i, b in enumerate(payload))
    
    return payload.decode("utf-8", errors="replace")

def export_html_to_pdf(html_path, pdf_path):
    chrome = find_chrome()
    if not chrome:
        print("ERROR: Chrome not found!")
        sys.exit(1)
    
    print(f"Chrome: {chrome}")
    
    # Encode file URL properly
    abs_path = os.path.abspath(html_path)
    file_url = "file://" + urllib.parse.quote(abs_path)
    print(f"URL: {file_url}")
    
    tmp_dir = tempfile.mkdtemp(prefix="chrome_pdf_")
    port = 9222
    
    chrome_proc = subprocess.Popen([
        chrome,
        "--headless=new",
        f"--remote-debugging-port={port}",
        f"--user-data-dir={tmp_dir}",
        "--disable-gpu",
        "--no-sandbox",
        "--disable-extensions",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-background-networking",
        "--window-size=1200,900",
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    print("Chrome headless starting...")
    time.sleep(3)
    
    try:
        import http.client
        import socket
        
        conn = http.client.HTTPConnection("localhost", port)
        conn.request("GET", "/json/list")
        resp = conn.getresponse()
        pages = json.loads(resp.read().decode())
        
        if not pages:
            print("No pages found, creating one...")
            conn.request("PUT", "/json/new?" + urllib.parse.quote(file_url, safe="/:"))
            resp = conn.getresponse()
            page = json.loads(resp.read().decode())
        else:
            page = pages[0]
        
        ws_url = page["webSocketDebuggerUrl"]
        print(f"WebSocket: {ws_url[:50]}...")
        
        # Parse ws URL
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname
        ws_port = parsed.port or 9222
        path = parsed.path
        
        # Connect via raw socket
        sock = socket.create_connection((host, ws_port))
        sock.settimeout(30)
        
        if not websocket_handshake(sock, f"{host}:{ws_port}", path):
            print("ERROR: WebSocket handshake failed")
            sys.exit(1)
        
        print("WebSocket connected")
        
        # Navigate
        ws_send(sock, json.dumps({
            "id": 1,
            "method": "Page.navigate",
            "params": {"url": file_url}
        }))
        result = ws_recv(sock)
        print(f"Navigate: OK")
        
        time.sleep(3)
        
        # Enable page events
        ws_send(sock, json.dumps({
            "id": 2,
            "method": "Page.enable"
        }))
        ws_recv(sock)
        
        # Print to PDF  
        print("Generating PDF...")
        ws_send(sock, json.dumps({
            "id": 3,
            "method": "Page.printToPDF",
            "params": {
                "landscape": False,
                "displayHeaderFooter": False,
                "printBackground": True,
                "preferCSSPageSize": False,
                "paperWidth": 8.27,
                "paperHeight": 11.69,
                "marginTop": 0.3,
                "marginBottom": 0.3,
                "marginLeft": 0.3,
                "marginRight": 0.3,
                "scale": 0.72
            }
        }))
        
        # Receive (may be large)
        raw = ws_recv(sock)
        result = json.loads(raw)
        
        if "result" in result and "data" in result["result"]:
            pdf_data = base64.b64decode(result["result"]["data"])
            with open(pdf_path, "wb") as f:
                f.write(pdf_data)
            size_kb = len(pdf_data) / 1024
            print(f"✓ PDF saved: {pdf_path}")
            print(f"  Size: {size_kb:.0f} KB")
        else:
            print(f"ERROR: {json.dumps(result)[:300]}")
        
        sock.close()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=5)
        except:
            chrome_proc.kill()
        subprocess.run(["rm", "-rf", tmp_dir], capture_output=True)
        print("Done.")

if __name__ == "__main__":
    if len(sys.argv) >= 3:
        export_html_to_pdf(sys.argv[1], sys.argv[2])
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        html_file = os.path.join(base, "oferta_novi.html")
        pdf_file = os.path.join(base, "NOVI_Garaze_Oferta_Wingrow_04.2026.pdf")
        export_html_to_pdf(html_file, pdf_file)
