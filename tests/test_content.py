import content


def test_pool_size():
    assert len(content.SUBJECTS) >= 60
    assert len(content.BODIES) >= 60


def test_get_email_returns_subject_and_body():
    subject, body = content.get_email()
    assert isinstance(subject, str) and len(subject) > 0
    assert isinstance(body, str) and len(body) > 0


def test_get_batch_returns_correct_count():
    batch = content.get_batch(10)
    assert len(batch) == 10


def test_get_batch_no_identical_pairs_in_small_batch():
    # With 60+ pool, a batch of 10 should have unique subject+body combos
    batch = content.get_batch(10)
    pairs = [(s, b) for s, b in batch]
    assert len(set(pairs)) == 10
