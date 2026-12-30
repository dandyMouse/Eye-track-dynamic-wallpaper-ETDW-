import { defineConfig } from 'vite';

export default defineConfig({
  base: './', // relative paths, so a build can later be loaded by a wallpaper host
  appType: 'mpa', // missing files return 404 instead of index.html
  server: { host: 'localhost', port: 5173, strictPort: true },
});
