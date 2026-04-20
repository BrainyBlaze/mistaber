"""Session + key based rate-limit bucket."""

from app.middleware.session_rate_limit import SessionRateLimiter, TokenBucket


def test_bucket_allows_under_limit():
    b = TokenBucket(capacity=3, refill_per_sec=1.0)
    assert b.take() is True
    assert b.take() is True
    assert b.take() is True


def test_bucket_denies_over_limit():
    b = TokenBucket(capacity=3, refill_per_sec=0.0)
    for _ in range(3):
        b.take()
    assert b.take() is False


def test_limiter_independent_buckets_per_session():
    limiter = SessionRateLimiter(rpm=60, write_rps=15)
    for _ in range(60):
        assert limiter.allow(session_id="a", key_id=1, is_write=False)
    # a at limit; b fresh
    assert limiter.allow(session_id="b", key_id=2, is_write=False)
    assert limiter.allow(session_id="a", key_id=1, is_write=False) is False


def test_limiter_write_bucket_independent_of_read():
    limiter = SessionRateLimiter(rpm=1000, write_rps=2)
    # write_rps of 2 means burst of 2 then rate-limited
    assert limiter.allow(session_id="s", key_id=1, is_write=True) is True
    assert limiter.allow(session_id="s", key_id=1, is_write=True) is True
    assert limiter.allow(session_id="s", key_id=1, is_write=True) is False
    # Reads on the same (s, 1) still allowed — separate rpm budget
    assert limiter.allow(session_id="s", key_id=1, is_write=False) is True
