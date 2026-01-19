#!/usr/bin/env python3

# Test character encoding
import sys

# Test data with Chinese characters
test_text = "这是中文测试文本"
print("Original:", [c.encode('utf-8') for c in test_text])
print("UTF-8 bytes:", test_text.encode('utf-8'))
print("UTF-16:", [ord(c) for c in test_text])
print("UTF-16 str:", [c for c in test_text])
print("UTF-16 list:", [c for c in test_text])
print("UTF-16 tuple:", tuple(c for c in test_text))
print("ASCII bytes:", test_text.encode('ascii', errors='ignore'))
print("UTF-32 bytes:", test_text.encode('utf-32', errors='ignore'))
print("UTF-32 str:", [c for c in test_text])
print("UTF-32 str:", ''.join([c for c in test_text]))

# Test different encoding
test_char = test_text[0]
print("Unicode escape:", test_char.encode('unicode_escape').decode('ascii'))
print("Unicode back:", test_char.encode('utf-8').decode('ascii', errors='ignore'))

# Test with emoji and special characters
test_emoji = "测试🎯衍射计算"
print("Emoji bytes:", test_emoji.encode('utf-8'))
print("Emoji decoded:", test_emoji.encode('utf-8').decode('utf-8'))
print("Emoji back again:", test_emoji.encode('utf-8').decode('utf-8'))

print("UTF-8 list:", list(test_emoji))