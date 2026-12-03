"""Small OpenAI HTTP adapter; keys are process-only and provider errors are redacted."""

import base64
import binascii
import json
import secrets
import urllib.error
import urllib.request


def post(url, payload, key, timeout=60):
    if not key:
        raise RuntimeError("OpenAI is not configured. Start with start-with-ai.cmd to enter your key privately.")
    request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + key,
    }, method="POST")
    return _perform(request, timeout)


def _perform(request, timeout):
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
        if not isinstance(result, dict):
            raise ValueError("Expected an object")
        return result
    except urllib.error.HTTPError as error:
        # Do not echo provider bodies: they may contain secret fragments or user text.
        status = error.code
        error.close()
        explanations = {
            400: "OpenAI rejected the request. Check the configured model and input format.",
            401: "OpenAI rejected the API key. Restart and enter a valid key.",
            403: "OpenAI denied access. Check account and model permissions.",
            404: "OpenAI model or endpoint is unavailable. Check the model name.",
            429: "OpenAI rate limit or API quota reached. Check API billing and retry later.",
        }
        raise RuntimeError(explanations.get(status, "OpenAI service error. Retry later.")) from None
    except (urllib.error.URLError, OSError, TimeoutError):
        raise RuntimeError("Cannot reach OpenAI or the request timed out. Check your connection and retry.") from None
    except (ValueError, UnicodeError):
        raise RuntimeError("OpenAI returned an invalid response. Retry later.") from None


def chat(url, model, key, system_prompt, user_message, timeout=60, history=None, max_tokens=1800, structured=False):
    messages = [{"role": "system", "content": system_prompt}]
    for message in (history or [])[-12:]:
        if isinstance(message, dict) and message.get("role") in ("user", "assistant"):
            messages.append({"role": message["role"], "content": str(message.get("content", ""))[:4000]})
    messages.append({"role": "user", "content": user_message})
    payload = {"model": model, "messages": messages, "max_tokens": max_tokens, "temperature": 0.7}
    if structured: payload['response_format'] = {'type':'json_object'}
    result = post(url, payload, key, timeout)
    try:
        content = result["choices"][0]["message"]["content"]
        if not isinstance(content, str) or not content.strip():
            raise ValueError()
        return content
    except (KeyError, IndexError, TypeError, ValueError):
        raise RuntimeError("OpenAI returned no usable text. Try a different request or model.") from None


def image(url, model, key, prompt, timeout=60):
    result = post(url, {"model": model, "prompt": prompt, "n": 1,
                        "output_format": "png"}, key, timeout)
    try:
        data = base64.b64decode(result["data"][0]["b64_json"], validate=True)
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError()
        return data
    except (KeyError, IndexError, TypeError, ValueError, binascii.Error):
        raise RuntimeError("OpenAI returned no valid PNG image. The existing portrait was kept.") from None


def edit_image(url, model, key, prompt, source, mime, timeout=60):
    if not key:
        raise RuntimeError('OpenAI is not configured.')
    boundary = 'journal-' + secrets.token_hex(16)
    parts = []
    for name, value in [('model', model), ('prompt', prompt), ('output_format', 'png')]:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    extension = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp'}.get(mime)
    if not extension:
        raise RuntimeError('Source must be a PNG, JPEG or WebP image.')
    parts.extend([f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="source.{extension}"\r\nContent-Type: {mime}\r\n\r\n'.encode(), source, f'\r\n--{boundary}--\r\n'.encode()])
    request = urllib.request.Request(url, data=b''.join(parts), headers={
        'Content-Type': f'multipart/form-data; boundary={boundary}', 'Authorization': 'Bearer ' + key}, method='POST')
    result = _perform(request, timeout)
    try:
        data = base64.b64decode(result['data'][0]['b64_json'], validate=True)
        if not data.startswith(b'\x89PNG\r\n\x1a\n'): raise ValueError()
        return data
    except (KeyError, IndexError, TypeError, ValueError, binascii.Error):
        raise RuntimeError('Image edit returned no valid PNG. The source image was kept.') from None
