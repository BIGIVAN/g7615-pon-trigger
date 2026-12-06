# g7615-pon-trigger

Trigger PON re-registration on a ZTE G7615 ONT stuck at O3, after a reboot or power cut.

Uses a raw socket (no telnet library — telnetlib fails on this device, raw socket in the foreground works). Checks `gpontest -gstate`, sends `gpontest -sreginfo_xg`, waits 25s, checks again for O5.

## Usage

```bash
export G7615_SN_SUFFIX="<your SN suffix>"
export G7615_AUTH_CODE="<your auth code>"
export G7615_TELNET_PASS="<telnet password>"
python3 pon-trigger.py
```

The ONT is at `192.168.1.1` by default; change `HOST` if yours differs.

## Security

**No secrets are in this repo.** SN suffix, auth code, and telnet password come only from environment variables. Never hardcode them, never commit a `.env` file with real values.
