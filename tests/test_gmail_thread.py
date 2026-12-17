import base64
import unittest

from gmail_context_agent.gmail_thread import decode_part, plain_text_from_payload


def encoded(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii")


class GmailThreadTests(unittest.TestCase):
    def test_extracts_plain_text_multipart(self) -> None:
        payload = {
            "mimeType": "multipart/alternative",
            "parts": [
                {
                    "mimeType": "text/html",
                    "body": {"data": encoded("<p>Hello<br>team</p>")},
                },
                {
                    "mimeType": "text/plain",
                    "body": {"data": encoded("Hello\nteam")},
                },
                {
                    "mimeType": "application/pdf",
                    "filename": "agenda.pdf",
                    "body": {"attachmentId": "ignored"},
                },
            ],
        }

        self.assertEqual(plain_text_from_payload(payload), "Hello\nteam")

    def test_attachment_only_payload_is_empty(self) -> None:
        payload = {
            "mimeType": "multipart/mixed",
            "parts": [
                {
                    "mimeType": "application/pdf",
                    "filename": "agenda.pdf",
                    "body": {"attachmentId": "ignored"},
                }
            ],
        }
        self.assertEqual(plain_text_from_payload(payload), "")

    def test_invalid_encoding_returns_empty(self) -> None:
        self.assertEqual(decode_part({"body": {"data": None}}), "")


if __name__ == "__main__":
    unittest.main()
