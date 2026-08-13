# RecruitAI Frontend - Index & Navigation

Complete index of the frontend project with quick links and navigation guide.

## 📚 Documentation

### Getting Started
- **[QUICKSTART.md](./QUICKSTART.md)** - Start here! 5-minute setup
- **[SETUP.md](./SETUP.md)** - Detailed installation guide
- **[README.md](./README.md)** - Complete documentation

### Project Information
- **[FEATURES.md](./FEATURES.md)** - All features explained
- **[INDEX.md](./INDEX.md)** - This file

### Additional Resources
- **[../FRONTEND_SUMMARY.md](../FRONTEND_SUMMARY.md)** - Project overview
- **[../README.md](../README.md)** - Main project README
- **[../ARCHITECTURE.md](../ARCHITECTURE.md)** - System architecture

## 🚀 Quick Start

```bash
cd frontend
npm install
npm run dev
# Visit http://localhost:5173
```

## 📁 Project Structure

### Pages (`src/pages/`)
- **Dashboard.tsx** - Main dashboard with metrics
- **Screenings.tsx** - List of all screenings
- **CreateScreening.tsx** - Create new screening
- **UploadResumes.tsx** - Upload resumes interface
- **ScreeningResults.tsx** - Ranked candidates
- **CandidateDetail.tsx** - Individual candidate profile
- **ComparisonView.tsx** - Compare candidates
- **Settings.tsx** - Configuration page
- **NotFound.tsx** - 404 page

### Components (`src/components/`)
- **Layout.tsx** - Main layout wrapper
- **Sidebar.tsx** - Navigation sidebar
- **Navbar.tsx** - Top navigation bar
- **ScoreCard.tsx** - Score display component
- **RecommendationBadge.tsx** - Status badge
- **LoadingSpinner.tsx** - Loading indicator
- **FileUpload.tsx** - Drag & drop upload
- **Charts.tsx** - Chart visualizations
- **ProgressIndicator.tsx** - Progress bars

### Hooks (`src/hooks/`)
- **useApi.ts** - API data fetching hooks
  - `useApi()` - Generic API hook
  - `useScreenings()` - Screening operations
  - `useCandidates()` - Candidate operations

### State Management (`src/store/`)
- **index.ts** - Zustand global store
  - Screening state
  - Candidate state
  - UI state
  - Filter state

### Types (`src/types/`)
- **index.ts** - All TypeScript type definitions
  - Screening types
  - Candidate types
  - Score types
  - API types

### Utils (`src/utils/`)
- **api.ts** - Axios API client
- **constants.ts** - App constants
- **helpers.ts** - Helper functions

### Config Files
- **App.tsx** - Main app component with routing
- **main.tsx** - React entry point
- **index.css** - Global styles
- **tailwind.config.js** - Tailwind CSS config
- **vite.config.ts** - Vite build config
- **tsconfig.json** - TypeScript config
- **package.json** - Dependencies

## 🔗 Page Routes

| Route | Component | Purpose |
|-------|-----------|---------|
| `/` | Dashboard | Overview and metrics |
| `/screenings` | Screenings | All screenings list |
| `/screenings/create` | CreateScreening | New screening form |
| `/screenings/:id/upload` | UploadResumes | Resume upload |
| `/screenings/:id` | ScreeningResults | Ranked candidates |
| `/screenings/:id/compare` | ComparisonView | Candidate comparison |
| `/candidates/:id` | CandidateDetail | Full candidate profile |
| `/settings` | Settings | Configuration page |
| `*` | NotFound | 404 page |

## 🎨 Component Hierarchy

```
App
├── Router
│   ├── Dashboard
│   ├── Screenings
│   │   └── Layout
│   │       ├── Sidebar
│   │       └── Navbar
│   ├── CreateScreening
│   │   └── Layout
│   ├── UploadResumes
│   │   ├── Layout
│   │   └── FileUpload
│   ├── ScreeningResults
│   │   ├── Layout
│   │   ├── ScoreCard
│   │   ├── RecommendationBadge
│   │   └── LoadingSpinner
│   ├── CandidateDetail
│   │   ├── Layout
│   │   ├── ScoreCard
│   │   ├── Charts
│   │   └── ProgressIndicator
│   ├── ComparisonView
│   │   └── Layout
│   ├── Settings
│   │   └── Layout
│   └── NotFound
└── Toaster (notifications)
```

## 📊 API Endpoints

All endpoints auto-proxied from `http://localhost:8000`

### Screenings
```
POST   /api/screenings              - Create screening
GET    /api/screenings              - List screenings
GET    /api/screenings/:id          - Get screening details
POST   /api/screenings/:id/analyze  - Analyze resumes
```

### Candidates
```
GET    /api/candidates/:id          - Get candidate details
GET    /api/candidates/:id/evidence - Get supporting evidence
POST   /api/candidates/compare      - Compare candidates
```

## 🛠️ Development Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| Dev | `npm run dev` | Start dev server |
| Build | `npm run build` | Build for production |
| Preview | `npm run preview` | Preview build locally |
| Lint | `npm run lint` | Check code quality |
| Type Check | `npm run type-check` | Check TypeScript |
| Format | `npm run format` | Format code |

## 🎯 Common Tasks

### Add a New Page
1. Create file in `src/pages/YourPage.tsx`
2. Import in `src/App.tsx`
3. Add route in Router
4. Add menu item in `src/components/Sidebar.tsx`

### Add a New Component
1. Create file in `src/components/YourComponent.tsx`
2. Import where needed
3. Use in pages/components

### Add a New Hook
1. Create file in `src/hooks/useYourHook.ts`
2. Export from `src/hooks/useYourHook.ts`
3. Import in components as needed

### Modify Styling
1. Edit Tailwind classes in components
2. Update `tailwind.config.js` for custom colors
3. Add to `src/index.css` for global styles

### Add New Type
1. Add to `src/types/index.ts`
2. Import where needed
3. Use for type safety

## 🚀 Deployment

### Build
```bash
npm run build
# Creates dist/ folder
```

### Deploy To
- **Vercel**: Connect GitHub repo
- **Netlify**: Deploy dist/ folder
- **AWS S3**: Upload dist files
- **Docker**: Build image
- **Any Static Host**: Copy dist files

### Environment Variables
```
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_NAME=RecruitAI
VITE_LOG_LEVEL=info
```

## 🔍 Search & Find

### By Feature
- Dashboard metrics → Dashboard.tsx
- Screening creation → CreateScreening.tsx
- Resume upload → UploadResumes.tsx + FileUpload.tsx
- Candidate results → ScreeningResults.tsx
- Candidate profile → CandidateDetail.tsx
- Charts → Charts.tsx
- Settings → Settings.tsx

### By Technology
- **API**: src/utils/api.ts
- **State**: src/store/index.ts
- **Hooks**: src/hooks/useApi.ts
- **Types**: src/types/index.ts
- **Styling**: tailwind.config.js
- **Routes**: src/App.tsx

### By Component Type
- **Pages**: src/pages/
- **Layouts**: src/components/Layout.tsx
- **UI Components**: src/components/
- **Charts**: src/components/Charts.tsx
- **Progress**: src/components/ProgressIndicator.tsx

## 📖 Learning Resources

### Understanding the Code
1. Start with `src/App.tsx` - See main routing
2. Look at `src/pages/Dashboard.tsx` - Understand page structure
3. Check `src/components/Layout.tsx` - See component structure
4. Review `src/store/index.ts` - Understand state
5. Study `src/hooks/useApi.ts` - See data fetching

### Best Practices
- Use TypeScript strict mode (enabled)
- Keep components small and focused
- Use custom hooks for logic
- Separate concerns (pages, components, utils)
- Add prop validation with types
- Use Tailwind for styling

## 🆘 Troubleshooting

### Build Errors
Check → `npm run build` output

### Type Errors
Check → `npm run type-check` output

### Lint Issues
Check → `npm run lint` output

### Runtime Errors
Check → Browser DevTools (F12) Console

## 📝 File Naming Conventions

- **Pages**: PascalCase.tsx (Dashboard.tsx)
- **Components**: PascalCase.tsx (ScoreCard.tsx)
- **Hooks**: camelCase starting with 'use' (useApi.ts)
- **Utils**: camelCase (helpers.ts)
- **Types**: index.ts (in types folder)
- **Styles**: tailwind.css or inline classes

## 🎓 Understanding the Architecture

### Data Flow
```
User Action
    ↓
Page Component
    ↓
API Hook (useApi)
    ↓
API Client (axios)
    ↓
Backend API
    ↓
Response
    ↓
Store Update (Zustand)
    ↓
Component Re-render
```

### State Management
```
App State (Zustand Store)
├── screenings[]
├── currentScreening
├── selectedCandidate
├── comparisonCandidates[]
├── filters
└── UI state
```

## 🚢 Release Checklist

- [ ] Run `npm run build` - builds successfully
- [ ] Run `npm run lint` - no lint errors
- [ ] Run `npm run type-check` - no type errors
- [ ] Test all pages - no console errors
- [ ] Test API calls - all endpoints working
- [ ] Test file upload - drag & drop works
- [ ] Test filters - filtering works
- [ ] Test navigation - all links work
- [ ] Review responsive design - mobile works
- [ ] Check bundle size - under 300KB

## 📱 Quick Navigation

- Start here: [QUICKSTART.md](./QUICKSTART.md)
- Setup guide: [SETUP.md](./SETUP.md)
- Full docs: [README.md](./README.md)
- Features: [FEATURES.md](./FEATURES.md)
- Project summary: [../FRONTEND_SUMMARY.md](../FRONTEND_SUMMARY.md)

## 🎉 Ready to Go!

Everything is set up and ready. Start with:
```bash
npm install
npm run dev
```

Then visit: http://localhost:5173

---

**Happy coding! 🚀**

*For detailed information, see the relevant documentation files.*
