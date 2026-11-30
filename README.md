# Emudhroll

Unenrollment using the compromised eMudhra intermediate CA certificates to intercept and spoof ChromeOS device management requests. Only works on ChromeOS versions 152 and below.

# Setup

1. Clone the repo:
   `git clone https://github.com/6etu/emudhroll-enhanced.git && cd emudhroll-enhanced`
2. Install a **patched mitmproxy build** that provides the `--emudhra` option (the stock package from PyPI cannot mint eMudhra certificates).
3. Install the remaining requirements:
   `pip install -r requirements.txt`
4. Run the proxy server:
   `python main.py [options]`

The proxy listens on port `8080` by default and only intercepts `m.google.com`; every other host is tunneled untouched.

## Options

| Option | Description |
| --- | --- |
| `-e`, `--enroll` | Temporarily re-enroll the device with the saved DMToken (see [Re-enrollment](#re-enrollment)). |
| `-p`, `--policy` | Dump the device policy to `policy.json`, then exit. |
| `-v`, `--verbose` | Enable mitmproxy verbose logging. |
| `-P`, `--port <port>` | Port for the proxy server to listen on (default: `8080`). |
| `--ca <mode>` | Certificate chain used to sign forged certs: `emudhra` (default), `emudhra-old` (Sectigo AAA cross-sign) or `default` (mitmproxy's own CA). |
| `--allow-host <host>` | Host that gets intercepted (default: `m.google.com`). |
| `--dump <dir>` | Write every intercepted request and response to `<dir>` for inspection. |
| `--no-intro` | Skip the launch animation. |

# Instructions

1. Powerwash the Chromebook.
2. On the welcome screen, open the quick settings tray in the bottom right corner, connect to Wi-Fi, and open the network's proxy settings from the same tray.
3. Select **Manual proxy configuration**.
4. Enable **Use the same proxy for all protocols**.
5. Enter your computer's local IP address and the proxy port (`8080` by default).
6. Continue through setup as normal and it should unenroll. It is necessary to do this as fast as possible, as revocation will occur if not done fast enough and you will have to powerwash and try again.

# Re-enrollment

If you previously unenrolled using permanent mode and still have your DMToken backup saved in `dmtoken.txt` (in the repository directory, in `deviceid:dmtoken` format), it is possible to temporarily re-enroll on versions 152 and below after the patch.

The instructions to use are the same as normal, just pass the `-e` argument to `main.py`. If `dmtoken.txt` does not exist, the script prompts for the device ID and DMToken and saves them to that file for next time.

> [!CAUTION]
> Due to the serverside changes, this will not persist after a powerwash.

# Diagnostics

Run with `-v` and read the log before changing anything:

- `-> GET /devicemanagement/...` followed by `<- 200` means the proxy answered **and** the device accepted the certificate. If the device still shows "Can't reach Google", the failing host is a different one (DNS/firewall), not the bypass.
- `!! connection failed ... tls` / `certificate` means the Chromebook refused our certificate. The chain is revoked on that build; no payload or code change can fix it.
- `--ca emudhra-old` serves the Sectigo AAA cross-sign instead of the emSign path (worth one try on older trust stores). `--ca default` uses mitmproxy's own CA, which ChromeOS will never trust - useful only to confirm the pipeline works.
- `--dump DIR` writes every intercepted request to `DIR` as `<flow-id>-<request>.req.bin` (plus a `.req.txt` with the method, URL and headers) and every response as `<flow-id>-<request>.resp.bin`.
- `python decode.py DIR/<flow>.resp.bin` turns a captured protobuf into readable JSON, which is how you see what Google actually answered (`error_message`, `register_response`, ...).

# Troubleshooting

**"Can't reach Google" error:** If the Chromebook is on version 152 or below, this indicates the compromised eMudhra certificates have been revoked and are no longer trusted by the client. You will need to powerwash and try again.

**"this mitmproxy build has no --emudhra option" error:** You are running the stock mitmproxy package. Install the patched build mentioned in [Setup](#setup).

**Chromebook not connecting to the proxy:** If no requests are being logged in verbose mode (`-v`), this is a firewall issue on the host side blocking incoming connections. Powerwashing will not help, as the issue will need to be resolved on the host side.

> [!WARNING]
> You must powerwash and try again for every failed attempt as there is a 99% chance that you got revoked.

# Credits

1. Lxrd for getting the unenrollment to work using the compromised eMudhra CA certificates
2. Katie for improving the scripts
3. eMudhra for being incompetent and even allowing this to happen
4. etu for making it a little bit better

[Join the Discord](https://discord.gg/d3B2FtxrpF)
