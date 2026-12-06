#!/usr/bin/env python3
"""Print an s3deploy -ignore pattern that matches every key EXCEPT this repo's files.

The trippyhippies.org bucket root also holds other projects (trans-game/, homework/,
el-pato/, ...). s3deploy lists the whole bucket root and plans to delete every remote key
it does not find in the source directory; keys matching -ignore are left alone instead.
s3deploy uses Go's RE2 regexps, which have no negative lookahead, so "everything but these
files" is spelled out as the complement of the exact file list, built from a trie.

Usage: s3deploy_ignore.py <site-dir>
The pattern is anchored and never matches a file under <site-dir>, so those files are
still uploaded; any other key (in the bucket or locally) is ignored.
"""
import os
import re
import sys

# Characters escaped inside a character class.
_CLASS_SPECIAL = set('\\]^-[')


def _lit(c):
    return re.escape(c)


def _cls(c):
    return '\\' + c if c in _CLASS_SPECIAL else c


def _build_trie(keys):
    root = {}
    for key in keys:
        node = root
        for c in key:
            node = node.setdefault(c, {})
        node[None] = True  # end of a key
    return root


def _complement(node):
    """Regex for suffixes s such that (prefix + s) is not a key, given prefix's trie node."""
    terminal = None in node
    children = sorted(c for c in node if c is not None)
    alts = []
    if not terminal:
        alts.append('')  # prefix itself is not a key
    if children:
        alts.append('[^' + ''.join(_cls(c) for c in children) + '].*')
        for c in children:
            alts.append(_lit(c) + _complement(node[c]))
    else:
        alts.append('.+')  # a key with no longer keys: anything longer is not a key
    return '(?:' + '|'.join(alts) + ')'


def ignore_pattern(keys):
    """Anchored RE2/Python pattern matching every string that is not one of keys."""
    keys = sorted(set(keys))
    if not keys:
        raise ValueError('no files to deploy')
    return '(?s)^' + _complement(_build_trie(keys)) + '$'


def site_keys(site_dir):
    keys = []
    for dirpath, _dirs, files in os.walk(site_dir):
        for name in files:
            rel = os.path.relpath(os.path.join(dirpath, name), site_dir)
            keys.append(rel.replace(os.sep, '/'))
    return sorted(keys)


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    print(ignore_pattern(site_keys(argv[1])))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
