from projects.gridflow.scripts.publish_s3 import sha256


def test_sha256_is_deterministic(tmp_path):
    p=tmp_path/'sample.bin'; p.write_bytes(b'portfolio-test')
    first=sha256(p)
    assert len(first)==64 and first==sha256(p)
