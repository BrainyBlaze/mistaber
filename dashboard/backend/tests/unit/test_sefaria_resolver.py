# dashboard/backend/tests/unit/test_sefaria_resolver.py
"""Tests for Sefaria text integration."""

import pytest
from unittest.mock import patch, MagicMock


def test_sefaria_text_query():
    """Test the sefariaText GraphQL query returns without errors."""
    from app.graphql.schema import schema

    query = '''
    query {
        sefariaText(reference: "Genesis 1:1") {
            reference
            hebrew
            english
        }
    }
    '''
    result = schema.execute_sync(query)
    assert result.errors is None
    # Result may be None if Sefaria API is unavailable, but should not error


def test_sefaria_text_query_with_links():
    """Test the sefariaText query includes links field."""
    from app.graphql.schema import schema

    query = '''
    query {
        sefariaText(reference: "Genesis 1:1") {
            reference
            hebrew
            english
            links {
                targetRef
                type
                snippet
            }
        }
    }
    '''
    result = schema.execute_sync(query)
    assert result.errors is None


def test_sefaria_text_resolver_success():
    """Test the resolver correctly parses Sefaria API response."""
    from app.graphql.resolvers.sefaria import get_sefaria_text

    mock_response = {
        "versions": [
            {
                "language": "he",
                "text": ["בְּרֵאשִׁית", "בָּרָא", "אֱלֹהִים"]
            },
            {
                "language": "en",
                "text": ["In the beginning", "God created", "the heavens"]
            }
        ]
    }

    with patch("app.graphql.resolvers.sefaria.httpx.Client") as mock_client:
        mock_instance = MagicMock()
        mock_client.return_value.__enter__ = MagicMock(return_value=mock_instance)
        mock_client.return_value.__exit__ = MagicMock(return_value=False)

        mock_response_obj = MagicMock()
        mock_response_obj.status_code = 200
        mock_response_obj.json.return_value = mock_response
        mock_instance.get.return_value = mock_response_obj

        result = get_sefaria_text("Genesis 1:1")

        assert result is not None
        assert result.reference == "Genesis 1:1"
        assert "בְּרֵאשִׁית" in result.hebrew
        assert result.english is not None
        assert "beginning" in result.english


def test_sefaria_text_resolver_api_failure():
    """Test the resolver handles API failures gracefully."""
    from app.graphql.resolvers.sefaria import get_sefaria_text

    with patch("app.graphql.resolvers.sefaria.httpx.Client") as mock_client:
        mock_instance = MagicMock()
        mock_client.return_value.__enter__ = MagicMock(return_value=mock_instance)
        mock_client.return_value.__exit__ = MagicMock(return_value=False)

        mock_response_obj = MagicMock()
        mock_response_obj.status_code = 404
        mock_instance.get.return_value = mock_response_obj

        result = get_sefaria_text("NonExistent 1:1")
        assert result is None


def test_sefaria_text_resolver_network_error():
    """Test the resolver handles network errors gracefully."""
    from app.graphql.resolvers.sefaria import get_sefaria_text

    with patch("app.graphql.resolvers.sefaria.httpx.Client") as mock_client:
        mock_client.return_value.__enter__ = MagicMock(side_effect=Exception("Network error"))

        result = get_sefaria_text("Genesis 1:1")
        assert result is None


def test_sefaria_text_resolver_string_text():
    """Test the resolver handles text as a single string (not list)."""
    from app.graphql.resolvers.sefaria import get_sefaria_text

    mock_response = {
        "versions": [
            {
                "language": "he",
                "text": "בְּרֵאשִׁית בָּרָא אֱלֹהִים"
            },
            {
                "language": "en",
                "text": "In the beginning God created"
            }
        ]
    }

    with patch("app.graphql.resolvers.sefaria.httpx.Client") as mock_client:
        mock_instance = MagicMock()
        mock_client.return_value.__enter__ = MagicMock(return_value=mock_instance)
        mock_client.return_value.__exit__ = MagicMock(return_value=False)

        mock_response_obj = MagicMock()
        mock_response_obj.status_code = 200
        mock_response_obj.json.return_value = mock_response
        mock_instance.get.return_value = mock_response_obj

        result = get_sefaria_text("Genesis 1:1")

        assert result is not None
        assert "בְּרֵאשִׁית" in result.hebrew
        assert "beginning" in result.english
