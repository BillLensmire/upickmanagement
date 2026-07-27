from __future__ import annotations

import logging

from django.conf import settings

logger = logging.getLogger(__name__)


def generate_posts(theme: str, scripture: str = '', notes: str = '', tone: str = 'encouraging') -> dict:
    """Call OpenAI to draft a Facebook post and an X (Twitter) post.

    Returns {'facebook': str, 'x': str, 'error': str|None}
    """
    api_key = getattr(settings, 'OPENAI_API_KEY', '')
    if not api_key:
        return {'facebook': '', 'x': '', 'error': 'OpenAI API key not configured.'}

    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)

        scripture_line = f"Scripture reference: {scripture}\n" if scripture else ''
        notes_line = f"Personal notes / context: {notes}\n" if notes else ''
        tone_map = {
            'encouraging': 'warm, encouraging, and uplifting',
            'reflective': 'thoughtful and reflective',
            'celebratory': 'joyful and celebratory',
        }
        tone_desc = tone_map.get(tone, 'warm and encouraging')

        prompt = (
            f"You are helping a Christian farmer write gratitude social media posts.\n"
            f"Theme of gratitude: {theme}\n"
            f"{scripture_line}"
            f"{notes_line}"
            f"Tone: {tone_desc}\n\n"
            f"Please write TWO posts:\n"
            f"1. FACEBOOK: A personal, heartfelt Facebook post (200-400 words). "
            f"Include the scripture if provided. Use line breaks for readability. "
            f"End with relevant hashtags.\n"
            f"2. X: A concise X (Twitter) post (maximum 280 characters). "
            f"Capture the essence. Include 1-2 hashtags.\n\n"
            f"Format your response exactly as:\n"
            f"FACEBOOK:\n<post text>\n\nX:\n<post text>"
        )

        response = client.chat.completions.create(
            model='gpt-4o',
            messages=[{'role': 'user', 'content': prompt}],
            max_tokens=800,
            temperature=0.7,
        )
        content = response.choices[0].message.content.strip()

        facebook_text = ''
        x_text = ''
        if 'FACEBOOK:' in content and '\nX:\n' in content:
            parts = content.split('\nX:\n', 1)
            facebook_text = parts[0].replace('FACEBOOK:', '').strip()
            x_text = parts[1].strip()[:280]
        else:
            facebook_text = content
            x_text = content[:280]

        return {'facebook': facebook_text, 'x': x_text, 'error': None}

    except Exception as exc:
        logger.exception("OpenAI generation failed: %s", exc)
        return {'facebook': '', 'x': '', 'error': str(exc)}
