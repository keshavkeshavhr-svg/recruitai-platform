# RecruitAI Frontend - Setup Guide

Complete guide to set up and run the RecruitAI frontend application.

## Prerequisites

- **Node.js**: v16 or higher ([Download](https://nodejs.org/))
- **npm**: v7 or higher (comes with Node.js)
- **Backend**: RecruitAI backend running on `http://localhost:8000`
- **Git**: For version control

## Installation Steps

### 1. Clone/Navigate to Frontend Directory

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

This will install all required packages defined in `package.json`:
- React 18
- TypeScript
- Tailwind CSS
- Vite
- And many more...

**Installation time**: ~3-5 minutes depending on internet speed

### 3. Create Environment File

```bash
# Copy the example environment file
cp .env.example .env
```

Edit `.env` if needed (optional for local development):
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=RecruitAI
VITE_LOG_LEVEL=info
```

### 4. Start Development Server

```bash
npm run dev
```

You should see output like:
```
  VITE v5.0.0  dev server running at:

  ➜  Local:   http://localhost:5173/
  ➜  press h to show help
```

### 5. Open in Browser

Visit: **http://localhost:5173**

The app should load and display the RecruitAI dashboard.

## Verifying Setup

### Check Backend Connection
1. Open browser DevTools (F12)
2. Go to Network tab
3. Create a new screening
4. You should see requests to `http://localhost:8000/api/...`

### Verify All Pages Load
- Dashboard: `/` ✓
- Screenings: `/screenings` ✓
- Create Screening: `/screenings/create` ✓
- Settings: `/settings` ✓

## Common Issues & Solutions

### Issue: Port 5173 Already in Use
```bash
# Use a different port
npm run dev -- --port 5174
```

### Issue: Cannot Connect to Backend
- Ensure backend is running: `python run.py`
- Check backend URL: Should be `http://localhost:8000`
- Check CORS headers in backend

### Issue: Module Not Found Errors
```bash
# Clear node_modules and reinstall
rm -rf node_modules
npm install
npm run dev
```

### Issue: TypeScript Errors
```bash
# Check types
npm run type-check

# May need to rebuild
npm run build
```

### Issue: Styles Not Loading
- Clear browser cache (Ctrl+Shift+Del)
- Restart dev server (Ctrl+C, then `npm run dev`)

## Development Workflow

### Live Reloading
The dev server includes hot module replacement (HMR):
- Change a component file
- Save (Ctrl+S)
- Browser automatically updates
- No full page reload needed

### Code Organization
```
src/
├── components/    # Reusable UI components
├── pages/         # Full page components
├── hooks/         # Custom React hooks
├── store/         # State management
├── types/         # TypeScript types
├── utils/         # Helper functions
```

### Adding New Pages
1. Create component in `src/pages/YourPage.tsx`
2. Add route in `src/App.tsx`
3. Add menu item in `src/components/Sidebar.tsx`

Example:
```typescript
// src/App.tsx
<Route path="/your-page" element={<YourPage />} />
```

## Building for Production

### Create Optimized Build

```bash
npm run build
```

This creates a `dist/` folder with production-ready files (~250KB gzipped).

### Preview Production Build Locally

```bash
npm run preview
```

Visit: http://localhost:4173

### Deploy to Hosting

The `dist/` folder can be deployed to:
- **Vercel**: Connect GitHub repo, auto-deploys on push
- **Netlify**: Drop `dist/` folder or connect GitHub
- **AWS S3**: Upload files, set up CloudFront CDN
- **Docker**: Create Docker image and deploy
- **Any static host**: Just copy files

## Development Tools

### Linting
```bash
npm run lint
```
Checks code quality and style issues.

### Type Checking
```bash
npm run type-check
```
Validates TypeScript types.

### Code Formatting
```bash
npm run format
```
Automatically formats code using Prettier.

## Environment Variables

Available environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend API URL |
| `VITE_APP_NAME` | `RecruitAI` | Application name |
| `VITE_LOG_LEVEL` | `info` | Logging level (debug, info, warn, error) |

## Debugging

### Browser DevTools
```javascript
// Open Console (F12) and check:
// 1. API requests (Network tab)
// 2. JavaScript errors (Console tab)
// 3. Component state (React DevTools extension)
```

### Redux DevTools
Install the [Redux DevTools Extension](https://github.com/reduxjs/redux-devtools-extension) to debug state changes.

### Enable Verbose Logging
Set in `.env`:
```env
VITE_LOG_LEVEL=debug
```

## Project Scripts

| Script | Purpose |
|--------|---------|
| `npm run dev` | Start dev server |
| `npm run build` | Build for production |
| `npm run preview` | Preview production build |
| `npm run lint` | Run linter |
| `npm run type-check` | Check TypeScript types |
| `npm run format` | Format code with Prettier |

## API Integration

The frontend communicates with backend at `http://localhost:8000`.

### API Endpoints

**Screenings**
- `GET /api/screenings` - List all screenings
- `POST /api/screenings` - Create screening
- `GET /api/screenings/:id` - Get screening details
- `POST /api/screenings/:id/analyze` - Analyze resumes

**Candidates**
- `GET /api/candidates/:id` - Get candidate details
- `GET /api/candidates/:id/evidence` - Get evidence

## Performance Optimization

The app includes:
- Code splitting (routes are lazy loaded)
- Tree-shaking (unused code removed)
- CSS minification (Tailwind)
- JavaScript minification
- Asset compression

## Security

- All API requests validated
- CORS enabled for backend
- Input sanitization on forms
- XSS protection through React
- No secrets in frontend code

## File Size

Production build size:
- JavaScript: ~180KB (gzipped)
- CSS: ~35KB (gzipped)
- Total: ~215KB (gzipped)

## Browser Support

- Chrome/Edge: Latest 2 versions
- Firefox: Latest 2 versions
- Safari: Latest 2 versions
- Mobile browsers: Latest versions

## Next Steps

1. ✅ Frontend running
2. ✅ Backend running
3. Create your first screening
4. Upload some resumes
5. View results and candidate details
6. Customize settings as needed

## Troubleshooting Commands

```bash
# Clear everything and start fresh
rm -rf node_modules dist .env
npm install
npm run dev

# Check Node version
node --version

# Check npm version
npm --version

# Check if backend is accessible
curl http://localhost:8000/api/health
```

## Support

- Check the main [README.md](./README.md) for more details
- Review [ARCHITECTURE.md](../ARCHITECTURE.md) for system design
- Check backend logs: `tail -f recruitai.log`
- Open an issue on GitHub

## Tips & Best Practices

### Development
- Use React DevTools Extension for debugging
- Keep components small and focused
- Use TypeScript for type safety
- Write meaningful commit messages

### Performance
- Avoid unnecessary re-renders with React.memo
- Use lazy loading for routes
- Optimize images and assets
- Monitor bundle size

### Accessibility
- Use semantic HTML
- Add ARIA labels where needed
- Test with keyboard navigation
- Test with screen readers

---

**Happy coding! 🚀**

*Last Updated: 2024*
