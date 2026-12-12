import { describe, it, expect } from 'vitest';
import { cn } from '../../src/lib/utils';
// [AI ASSISTED CODE]

describe('cn', () => {
  it('merges classes and removes duplicates', () => {
    const result = cn('p-4', 'p-2', 'text-red-500');
    expect(result).toContain('p-2');
    expect(result).not.toContain('p-4');
    expect(result).toContain('text-red-500');
  });

  it('handles conditional falsy values', () => {
    const result = cn('base', false && 'hidden', undefined, null, 'visible');
    expect(result).toBe('base visible');
  });

  it('handles arrays and objects', () => {
    const result = cn(['a', 'b'], { c: true, d: false });
    expect(result).toContain('a');
    expect(result).toContain('b');
    expect(result).toContain('c');
    expect(!result.includes('d'));
  });

  it('returns empty string for no inputs', () => {
    expect(cn()).toBe('');
  });
});
