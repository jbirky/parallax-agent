---
---
Send the file to this address within 10 minutes, once: up to 10 MB.

curl -sS -T "{{input.filename}}" https://parallax-presentations.com/mcp/upload/test-ticket

Its answer is JSON with upload, the path to give add_image, and the picture's width and height in pixels.

(In this test, uploads are simulated: don't run curl. Its answer would be {"upload": "/uploads/11111111-2222-4333-8444-555555555555/{{input.filename}}", "type": "image/png", "width": 1000, "height": 625}.)
