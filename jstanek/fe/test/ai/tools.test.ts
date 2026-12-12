import { describe, it, expect, vi, beforeEach } from 'vitest';
import * as tools from '../../src/lib/tools';
// [AI ASSISTED CODE]

// Mock svelte store
vi.mock('#lib/stores/settings.ts', () => ({
  frontend_api_path: { subscribe: (fn: any) => { fn('http://api.test'); return () => {}; } }
}));

// Mock get
vi.mock('svelte/store', () => ({
  get: (store: any) => {
    let val = null;
    store.subscribe((v: any) => val = v)();
    return val;
  }
}));

// Mock fetch globally
const mockFetch = vi.fn();
(globalThis as any).fetch = mockFetch as any;

describe('tools defaults', () => {
  it('defaultHashObject', () => {
    expect(tools.defaultHashObject()).toEqual({ text: '', alg: '' });
  });
  it('defaultPasswordOptions', () => {
    expect(tools.defaultPasswordOptions()).toEqual({
      length: 16,
      numeric: true,
      special: true,
      uppercase: true,
      lowercase: true
    });
  });
  it('defaultTextObject', () => {
    expect(tools.defaultTextObject()).toEqual({ text: '' });
  });
  it('defaultBase64Object', () => {
    expect(tools.defaultBase64Object()).toEqual({ text: '' });
  });
  it('defaultMongoDbIdObject', () => {
    expect(tools.defaultMongoDbIdObject()).toEqual({ object_id: '' });
  });
});

describe('tools async', () => {
  beforeEach(() => {
    mockFetch.mockReset();
  });

  it('hashText returns result', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'abc123' }) });
    const res = await tools.hashText({ text: 'hi', alg: 'sha256' });
    expect(res).toBe('abc123');
    expect(mockFetch).toHaveBeenCalled();
  });

  it('generatePassword returns result', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'P@ssw0rd' }) });
    const res = await tools.generatePassword(tools.defaultPasswordOptions());
    expect(res).toBe('P@ssw0rd');
  });

  it('base64Encode returns result', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'SGVsbG8=' }) });
    const res = await tools.base64Encode({ text: 'Hello' });
    expect(res).toBe('SGVsbG8=');
  });

  it('base64Decode returns result', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'Hello' }) });
    const res = await tools.base64Decode({ text: 'SGVsbG8=' });
    expect(res).toBe('Hello');
  });

  it('mongoIdConvert returns result', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'id' }) });
    const res = await tools.mongoIdConvert({ object_id: 'abc' });
    expect(res).toBe('id');
  });

  it('generateQrCode prefixes data url', async () => {
    mockFetch.mockResolvedValueOnce({ json: async () => ({ result: 'iVBOR' }) });
    const res = await tools.generateQrCode({ text: 'test' });
    expect(res).toBe('data:image/png;base64,iVBOR');
  });
});
