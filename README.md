# TURAN BAYRAK TIF -> PNG converter

Private conversion service. `GET /health` checks status. `POST /convert` accepts TIFF bytes with `Content-Type: image/tiff` and `X-Converter-Token` header, returns PNG bytes. First TIFF page only. Max 80 MB input by default. Timeout 120 seconds. No Supabase credentials stored here.

## Render
Create a **Web Service** using this GitHub repository; runtime **Docker**. Add environment variable `CONVERTER_TOKEN` with a long random secret, and choose an appropriate paid always-on plan for production. Never commit secrets to GitHub. The service alone does not trigger automatically; a separate authenticated Supabase Edge Function and TBPanel integration are required.

## Security / limits
Keep the repo private; protect `/convert` with the token. Only trusted server-side callers should use it. The token must never appear in browser JavaScript. Test with representative professional TIFFs before production. ImageMagick resource limits and Render memory may require tuning for large TIFFs.
