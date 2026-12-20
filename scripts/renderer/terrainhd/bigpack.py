"""Pack a folder into a BIG archive (BIGF, as BIGFileSystem.cpp reads it).

  bigpack.py <root> <out.big>

Every file under <root> goes in with its path relative to <root>, backslashes, e.g.
Art\\TerrainHD\\TBGrass01.tga. Header: 'BIGF', archive size (little endian), file count and
offset of the first file's data (big endian); then per file offset and size (big endian) and
the null-terminated path; then the data.
"""
import hashlib
import os
import struct
import sys


def pack(root, out):
    files = []
    for d, _, names in os.walk(root):
        for n in names:
            full = os.path.join(d, n)
            files.append((os.path.relpath(full, root).replace('/', '\\'), full))
    files.sort(key=lambda f: f[0].lower())
    directory = sum(8 + len(name.encode('ascii')) + 1 for name, _ in files)
    data_start = 16 + directory
    offset = data_start
    entries = []
    for name, full in files:
        size = os.path.getsize(full)
        entries.append((offset, size, name))
        offset += size
    total = offset
    assert total < 2**31, 'BIG files above 2 GB are not read'
    with open(out, 'wb') as f:
        f.write(b'BIGF' + struct.pack('<I', total) + struct.pack('>II', len(files), data_start))
        for off, size, name in entries:
            f.write(struct.pack('>II', off, size) + name.encode('ascii') + b'\0')
        assert f.tell() == data_start
        for _, full in files:
            f.write(open(full, 'rb').read())
        assert f.tell() == total
    h = hashlib.sha256(open(out, 'rb').read()).hexdigest()
    print(f'{out}: {len(files)} Dateien, {total} Bytes, SHA256 {h}')


if __name__ == '__main__':
    pack(sys.argv[1], sys.argv[2])
