import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/svelte';
import Footer from '../../src/lib/components/Footer.svelte';
import TimelinePoint from '../../src/lib/components/TimelinePoint.svelte';
// [AI ASSISTED CODE]

describe('Component rendering', () => {
  it('Footer renders copyright and links', () => {
    render(Footer);
    const year = new Date().getFullYear();
    expect(screen.getByText(new RegExp(`Copyright © ${year} Jaroslav Staněk`))).toBeTruthy();
    const pythonLink = screen.getByRole('link', { name: 'Python' });
    expect(pythonLink.getAttribute('href')).toBe('https://www.python.org/');
    const kitLink = screen.getByRole('link', { name: 'SvelteKit' });
    expect(kitLink.getAttribute('href')).toBe('https://kit.svelte.dev/');
  });

  it('TimelinePoint renders point data when provided', () => {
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
});


