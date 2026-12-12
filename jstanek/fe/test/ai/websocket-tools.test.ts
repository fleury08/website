import { describe, it, expect, vi, beforeEach } from 'vitest';
import { createWsConnection } from '../../src/lib/websocket-tools';
// [AI ASSISTED CODE]

describe('createWsConnection', () => {
  const originalBrowser = (globalThis as any).window;

  beforeEach(() => {
    vi.resetModules();
  });

  it('returns null when not browser', async () => {
    // mock $app/environment
    vi.doMock('$app/environment', () => ({ browser: false }));
    const { createWsConnection: fn } = await import('../../src/lib/websocket-tools');
    expect(fn('/test')).toBeNull();
  });

  it('creates WebSocket in browser', async () => {
    const MockWs = vi.fn().mockImplementation(function(this: any, url: string) {
      this.url = url;
      this.addEventListener = vi.fn();
    });
    (globalThis as any).window = {
      location: { protocol: 'https:', host: 'example.com' }
    };
    // @ts-ignore
    (globalThis as any).WebSocket = MockWs;

    vi.doMock('$app/environment', () => ({ browser: true }));
    const { createWsConnection: fn } = await import('../../src/lib/websocket-tools');
    const ws = fn('/socket');
    expect(MockWs).toHaveBeenCalledWith('wss://example.com/socket');
    expect(ws).not.toBeNull();
  });
});
