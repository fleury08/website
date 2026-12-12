import { defineConfig } from 'vitest/config';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import tailwindcss from '@tailwindcss/vite';
import { resolve } from 'path';

// [AI ASSISTED CODE]
const __dirname = import.meta.dirname;

export default defineConfig({
  plugins: [
    svelte({
      compilerOptions: {
        dev: true
      }
    }),
    tailwindcss()
  ],
  resolve: {
    alias: {
      '$app/environment': resolve(__dirname, 'test/mocks/$app/environment.ts'),
      '$app/stores': resolve(__dirname, 'test/mocks/$app/stores.ts'),
      '$app/navigation': resolve(__dirname, 'test/mocks/$app/navigation.ts'),
      '$lib': resolve(__dirname, 'src/lib')
    },
    conditions: ['browser']
  },
  test: {
    environment: 'jsdom',
    include: ['src/**/*.{test,spec}.{ts,js,svelte}', 'test/**/*.{test,spec}.{ts,js,svelte}'],
    setupFiles: []
  }
});
