import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/svelte';
import TimelinePoint from '../../src/lib/components/TimelinePoint.svelte';
// [AI ASSISTED CODE]

describe('TimelinePoint', () => {
  it('renders point data when provided', () => {
    const point = {
      date: new Date('2022-01-01'),
      title: 'Test Title',
      url: 'https://example.com',
      text: 'Some text',
      img: undefined
    };
    render(TimelinePoint, { props: { point } });
    expect(screen.getByText('2022')).toBeTruthy();
    expect(screen.getByText('Test Title')).toBeTruthy();
    const link = screen.getByRole('link', { name: 'https://example.com' });
    expect(link.getAttribute('href')).toBe('https://example.com');
  });

  it('renders nothing when point is undefined', () => {
    const { container } = render(TimelinePoint, { props: { point: undefined } });
    // Component uses {#if point} so container should be empty
    expect(container.textContent?.trim()).toBe('');
  });
});
