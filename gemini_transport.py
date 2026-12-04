"""Gemini text adapter. Credentials stay in headers, never URLs or errors."""

import json
import re
import socket
import urllib.error
import urllib.request


DEFAULT_MODEL = 'gemini-3.5-flash-lite'



def request_error_hint(error):
    """Classify a 400 without exposing provider text, keys or creative material."""
    try:
        body = json.loads(error.read(65536).decode('utf-8'))
        info = body.get('error', {})
        if not isinstance(info, dict):
            return None
        details = info.get('details', [])
        if not isinstance(details, list):
            details = []
        reasons = {d.get('reason') for d in details if isinstance(d, dict) and isinstance(d.get('reason'), str)}
        message = info.get('message', '')
        message = message.lower() if isinstance(message, str) else ''
        if 'API_KEY_INVALID' in reasons or 'api key not valid' in message or 'invalid api key' in message:
            return 'Gemini reported an invalid API key. Restart and enter a valid AI Studio key.'
        if any(word in message for word in ('responsejsonschema', 'response_json_schema', 'responseschema', 'response_schema', 'json schema', 'anyof', 'additionalproperties')):
            return 'Gemini rejected the structured-output settings. Your saved work is unchanged.'
        if 'invalid json payload' in message or 'unknown name' in message:
            return 'Gemini rejected an unsupported request field or payload format. Your saved work is unchanged.'
    except (ValueError, UnicodeError, OSError, AttributeError, TypeError):
        pass
    return None


def _payload(model, key, system_prompt, user_message, history=None,
             max_tokens=1800, structured=False):
    if not key:
        raise RuntimeError('Gemini is not configured. Start with start-with-gemini.cmd.')
    if not re.fullmatch(r'[A-Za-z0-9._-]+', model):
        raise RuntimeError('Invalid Gemini model name.')
    contents = []
    for message in (history or [])[-12:]:
        if isinstance(message, dict) and message.get('role') in ('user', 'assistant'):
            contents.append({'role': 'model' if message['role'] == 'assistant' else 'user',
                             'parts': [{'text': str(message.get('content', ''))[:4000]}]})
    contents.append({'role': 'user', 'parts': [{'text': user_message}]})
    config = {'maxOutputTokens': max_tokens, 'temperature': 0.7}
    if structured:
        config['responseMimeType'] = 'application/json'
    return {'systemInstruction': {'parts': [{'text': system_prompt}]},
            'contents': contents, 'generationConfig': config}


def count_tokens(model, key, system_prompt, user_message, timeout=30, history=None,
                 max_tokens=1800, structured=False):
    payload = _payload(model, key, system_prompt, user_message, history, max_tokens, structured)
    request = urllib.request.Request(
        f'https://generativelanguage.googleapis.com/v1beta/models/{model}:countTokens',
        data=json.dumps({'generateContentRequest': {'model': 'models/' + model, **payload}}).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        status = error.code
        error.close()
        raise RuntimeError(f'Gemini token preflight failed (HTTP {status}); generation was not sent. Check the project or try again deliberately.') from None
    except (urllib.error.URLError, OSError, TimeoutError, ValueError, UnicodeError):
        raise RuntimeError('Gemini token preflight failed; generation was not sent. Check the connection before trying again.') from None
    count = result.get('totalTokens') if isinstance(result, dict) else None
    if type(count) is not int or count < 0:
        raise RuntimeError('Gemini token preflight returned no valid input count; generation was not sent.')
    return count


def chat(model, key, system_prompt, user_message, timeout=60, history=None,
         max_tokens=1800, structured=False, usage_callback=None):
    payload = _payload(model, key, system_prompt, user_message, history, max_tokens, structured)
    request = urllib.request.Request(
        f'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': key}, method='POST')
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as error:
        status = error.code
        diagnostic = request_error_hint(error) if status == 400 else None
        error.close()
        messages = {
            400: diagnostic or 'Gemini rejected the request format or parameters. Your saved work is unchanged.',
            401: 'Gemini rejected the API key. Restart and enter a valid AI Studio key.',
            403: 'Gemini denied access. Check API key permissions and regional availability.',
            404: 'Gemini model is unavailable. Check the model name in AI Studio.',
            429: 'Gemini free quota or rate limit reached. Wait and retry; check AI Studio limits. No paid fallback was used.',
            500: 'Gemini could not complete this request. Try again shortly.',
            502: 'The Gemini request failed at an API gateway. Try again shortly.',
            503: 'Gemini API is temporarily unavailable. Try again shortly.',
            504: 'The Gemini API gateway timed out. Try again shortly.',
        }
        raise RuntimeError(messages.get(status, 'Gemini API request failed. Retry later.') + f' (HTTP {status})') from None
    except (urllib.error.URLError, OSError, TimeoutError) as error:
        reason=getattr(error,'reason',error)
        if isinstance(reason,socket.gaierror):
            raise RuntimeError('Cannot resolve the Gemini API hostname (DNS lookup failed). Check this runtime network connection; the API key has not been validated.') from None
        if isinstance(reason,PermissionError) or getattr(reason,'winerror',None)==10013:
            raise RuntimeError('This runtime blocked the network connection to Gemini. The API key has not been validated.') from None
        if isinstance(reason,TimeoutError):
            raise RuntimeError('The Gemini connection timed out. No complete reply was received; retry only after checking the connection.') from None
        raise RuntimeError('Cannot reach Gemini or the request timed out. Check your connection and retry.') from None
    except (ValueError, UnicodeError):
        raise RuntimeError('Gemini returned an invalid response. Retry later.') from None
    if usage_callback is not None:
        raw = result.get('usageMetadata') if isinstance(result, dict) else None
        allowed = ('promptTokenCount', 'candidatesTokenCount', 'totalTokenCount',
                   'thoughtsTokenCount', 'cachedContentTokenCount', 'toolUsePromptTokenCount')
        usage = {name: raw[name] for name in allowed
                 if isinstance(raw, dict) and type(raw.get(name)) is int and raw[name] >= 0}
        usage_callback(usage or None)
    try:
        candidate = result['candidates'][0]
        if candidate.get('finishReason') not in (None, 'STOP'):
            raise ValueError()
        reply = ''.join(part.get('text', '') for part in candidate['content']['parts']
                        if not part.get('thought'))
        if not reply.strip():
            raise ValueError()
        return reply
    except (KeyError, IndexError, TypeError, ValueError, AttributeError):
        raise RuntimeError('Gemini returned no complete usable reply (blocked or output limit). Try a shorter request.') from None
