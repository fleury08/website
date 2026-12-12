import { describe, it, expect, vi } from 'vitest';
import { handleHover, resetStyles, spinCoin } from '../../src/lib/components/CoinParallax/coin-parallax';
// [AI ASSISTED CODE]

describe('coin-parallax', () => {
  it('handleHover sets transform and opacity', () => {
    const style = {
      transform: '',
      setProperty: vi.fn(),
    };
    const currentTarget = {
      clientWidth: 200,
      clientHeight: 200,
      offsetLeft: 10,
      offsetTop: 20,
      style
    } as unknown as HTMLElement;
    const ev = {
      clientX: 110,
      clientY: 120,
      currentTarget
    } as unknown as MouseEvent;
    handleHover(ev);
    expect(style.transform).toContain('perspective(200px)');
    expect(style.setProperty).toHaveBeenCalled();
  });

  it('spinCoin adds class', () => {
    const el = { classList: { add: vi.fn() } } as unknown as HTMLElement;
    const ev = { target: el } as unknown as MouseEvent;
    spinCoin(ev);
    expect(el.classList.add).toHaveBeenCalledWith('coin-rotate');
  });

  it('resetStyles schedules reset', () => {
    vi.useFakeTimers();
    const el = {
      clientWidth: 100,
      style: { transform: '', transitionDuration: '', setProperty: vi.fn() }
    } as unknown as HTMLElement;
    const ev = { target: el } as unknown as MouseEvent;
    resetStyles(ev);
    vi.advanceTimersByTime(200);
    expect(el.style.transform).toContain('rotateX(0deg)');
    vi.useRealTimers();
  });
});
