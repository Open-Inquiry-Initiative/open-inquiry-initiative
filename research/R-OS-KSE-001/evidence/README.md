The full held-out transcript is stored as gzip compressed, base64 encoded text. Reconstruct the exact hashed bytes with Python from the project directory.

```powershell
python -c "import base64,gzip,pathlib; p=pathlib.Path('evidence'); (p/'hds.json').write_bytes(gzip.decompress(base64.b64decode((p/'hds.json.gz.b64').read_bytes())))"
```

Verify the reconstructed file using the digest in SHA256SUMS. The archive contains only synthetic held-out trials.
