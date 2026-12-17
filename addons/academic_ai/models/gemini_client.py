"""Small Gemini REST client; never logs credentials or course text."""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from odoo.exceptions import UserError


MODEL_DEFAULT = "gemini-3.8-flash"
MAX_CHARS = 900_000
CHUNK_CHARS = 30_000


def split_text(text, limit=CHUNK_CHARS):
    text = text.strip()
    if len(text) <= limit:
        return [text]
    chunks, remaining = [], text
    while remaining:
        cut = min(limit, len(remaining))
        if cut < len(remaining):
            boundary = remaining.rfind("\n", 0, cut)
            if boundary < cut // 2:
                boundary = remaining.rfind(" ", 0, cut)
            if boundary > cut // 2:
                cut = boundary
        chunks.append(remaining[:cut].strip())
        remaining = remaining[cut:].strip()
    return chunks


def _request(prompt, model, api_key, deadline):
    url = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent".format(
        urllib.parse.quote(model, safe="")
    )
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4096},
    }).encode("utf-8")
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "x-goog-api-key": api_key}, method="POST")
    for attempt in range(3):
        try:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise UserError("Délai global Gemini dépassé. Essayez un support plus court.")
            with urllib.request.urlopen(request, timeout=min(105, remaining)) as response:
                payload = json.loads(response.read().decode("utf-8"))
            candidates = payload.get("candidates")
            if not candidates or candidates[0].get("finishReason") != "STOP":
                raise UserError("Gemini a bloqué ou interrompu la génération. Vérifiez le support.")
            text = "".join(part.get("text", "") for part in candidates[0]["content"]["parts"]
                           if not part.get("thought")).strip()
            if not text:
                raise UserError("Gemini a renvoyé un résumé vide.")
            return text
        except urllib.error.HTTPError as error:
            status = error.code
            if status in (429, 500, 502, 503, 504) and attempt < 2:
                try:
                    delay = min(5, max(1, int(error.headers.get("Retry-After", 2 ** attempt))))
                except (TypeError, ValueError):
                    delay = 2 ** attempt
                time.sleep(delay)
                continue
            if status == 429:
                raise UserError("Quota Gemini atteint (HTTP 429). Réessayez plus tard.")
            if status in (400, 401, 403, 404):
                raise UserError("Gemini a refusé la requête (HTTP {}). Vérifiez la clé, le modèle et les droits du projet.".format(status))
            raise UserError("Gemini est temporairement indisponible (HTTP {}). Réessayez plus tard.".format(status))
        except TimeoutError:
            # A timed-out POST may already have used quota. Do not replay it.
            raise UserError("Délai de réponse Gemini dépassé. Vérifiez le quota avant de relancer.") from None
        except urllib.error.URLError as error:
            if isinstance(error.reason, TimeoutError):
                raise UserError("Délai de connexion à Gemini dépassé.") from None
            raise UserError("Connexion à Gemini impossible. Vérifiez le réseau, le proxy et les certificats.") from None
        except OSError:
            raise UserError("Connexion interrompue pendant la réponse Gemini.") from None
        except (ValueError, KeyError, IndexError, TypeError, AttributeError):
            raise UserError("Format de réponse Gemini invalide. Aucun résumé enregistré.") from None
    raise UserError("Gemini n'a pas répondu après plusieurs tentatives.")


def generate_summary(text, model=None):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise UserError("La variable d'environnement GEMINI_API_KEY n'est pas configurée pour le service Odoo.")
    if not text or not text.strip():
        raise UserError("Le document ne contient aucun texte exploitable.")
    if len(text) > MAX_CHARS:
        raise UserError("Le document extrait dépasse la limite de {} caractères.".format(MAX_CHARS))
    model = model or os.environ.get("GEMINI_MODEL", MODEL_DEFAULT)
    chunks = split_text(text)
    deadline = time.monotonic() + 110
    partials = []
    for index, chunk in enumerate(chunks, 1):
        prompt = (
            "Tu es un assistant pédagogique. Rédige en français un résumé fidèle, clair et structuré du support. "
            "N'invente aucune donnée et indique quand une formule ou information n'est pas présente. "
            "Couvre: titre du cours, introduction, concepts principaux, définitions importantes, explications, "
            "formules éventuelles, points essentiels à mémoriser et conclusion. "
            "Pour un fragment, fournis les éléments utiles sans prétendre conclure le cours entier.\n\n"
            "Fragment {}/{}:\n{}".format(index, len(chunks), chunk)
        )
        partials.append(_request(prompt, model, api_key, deadline))
    if len(partials) == 1:
        return partials[0], model
    final_prompt = (
        "Fusionne ces synthèses partielles en un résumé final unique, fidèle et rédigé en français. "
        "Structure avec les sections: Titre du cours, Introduction, Concepts principaux, Définitions importantes, "
        "Explications, Formules éventuelles, Points essentiels à mémoriser, Conclusion. Évite les répétitions.\n\n"
        + "\n\n".join(partials)
    )
    return _request(final_prompt, model, api_key, deadline), model
