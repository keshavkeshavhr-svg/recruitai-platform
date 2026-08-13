# RecruitAI Frontend - Quick Start

Get the frontend running in 5 minutes.

## 🚀 Start Here

### 1. Install (1 minute)
```bash
cd frontend
npm install
```

### 2. Start (1 minute)
```bash
npm run dev
```

### 3. Open (1 minute)
```
http://localhost:5173
```

### 4. Create Screening (2 minutes)
- Click "New Screening"
- Enter job title and description
- Click "Continue"
- Upload resumes (drag & drop)
- Click "Start Analysis"

### Done! 🎉

## What You Get

✅ **Dashboard** - Overview of all screenings
✅ **Screening Management** - Create and manage screenings
✅ **Resume Upload** - Drag & drop file upload
✅ **Results** - Ranked candidates with scores
✅ **Candidate Details** - Deep dive into each candidate
✅ **Comparison** - Compare candidates side-by-side
✅ **Charts** - Visual score breakdowns
✅ **Settings** - Customize your experience

## Key Pages

| Page | URL | Purpose |
|------|-----|---------|
| Dashboard | `/` | Overview & stats |
| Screenings | `/screenings` | All screenings list |
| Create | `/screenings/create` | New screening |
| Results | `/screenings/:id` | Ranked candidates |
| Candidate | `/candidates/:id` | Full candidate profile |
| Compare | `/screenings/:id/compare` | Side-by-side comparison |
| Settings | `/settings` | Configuration |

## Common Tasks

### View All Screenings
1. Click "Screenings" in sidebar
2. See list of all screenings
3. Filter by status or search

### Analyze Resumes
1. Click "New Screening"
2. Enter job details
3. Click "Continue"
4. Upload resumes
5. Click "Start Analysis"
6. Wait for results

### Compare Candidates
1. Go to screening results
2. Select 2-4 candidates
3. Click "Compare"
4. See side-by-side metrics

### Adjust Thresholds
1. Go to Settings
2. Update scoring thresholds
3. Click "Save Settings"
4. Changes apply immediately

## Features at a Glance

### Screening Creation
- ✅ Job description parsing
- ✅ Requirement extraction
- ✅ Customizable weights
- ✅ Real-time validation

### Resume Upload
- ✅ Drag & drop interface
- ✅ Batch upload (up to 50)
- ✅ PDF, DOC, DOCX support
- ✅ File size validation

### Results Display
- ✅ Ranked candidate list
- ✅ Score breakdown
- ✅ Recommendations
- ✅ Advanced filtering

### Candidate Analysis
- ✅ Skill assessment
- ✅ Experience review
- ✅ Education profile
- ✅ Supporting evidence

### Visualizations
- ✅ Score charts
- ✅ Progress indicators
- ✅ Radar charts
- ✅ Distribution charts

### Settings
- ✅ API configuration
- ✅ Display preferences
- ✅ Scoring thresholds
- ✅ Export formats

## Troubleshooting

### Can't connect to backend?
```bash
# Make sure backend is running
python run.py  # in the root directory
```

### Port 5173 in use?
```bash
npm run dev -- --port 5174
```

### Build issues?
```bash
rm -rf node_modules
npm install
npm run dev
```

## Next Steps

1. ✅ Frontend installed and running
2. ✅ Create your first screening
3. ✅ Upload test resumes
4. ✅ Review results
5. ✅ Explore candidate details
6. ✅ Customize settings
7. 🎯 Deploy to production

## Documentation

- **Full Setup**: See [SETUP.md](./SETUP.md)
- **All Features**: See [FEATURES.md](./FEATURES.md)
- **Architecture**: See [README.md](./README.md)
- **Project Details**: See [../README.md](../README.md)

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+S` | Save (in settings) |
| `Ctrl+/` | Search screenings |
| `Esc` | Close modals |
| `Tab` | Navigate inputs |

## API Endpoints (Auto-proxied)

All `/api/*` requests are proxied to `http://localhost:8000`

```
POST /api/screenings
GET /api/screenings
GET /api/screenings/:id
POST /api/screenings/:id/analyze
GET /api/candidates/:id
GET /api/candidates/:id/evidence
```

## Tips

💡 **Pro Tips:**
- Use filters to focus on candidates above your threshold
- Compare top candidates to make final decision
- Review evidence for confidence in scoring
- Export results for sharing with team
- Customize scoring weights per screening
- Create screening templates for consistency

## Performance

- ⚡ Fast load time: ~1-2 seconds
- 📱 Mobile optimized
- 🎨 Smooth animations
- 💾 Efficient caching
- 🔄 Real-time updates

## Support

Need help?
- Check [README.md](./README.md) for more details
- Review [SETUP.md](./SETUP.md) for installation
- See [FEATURES.md](./FEATURES.md) for all features
- Check browser console for errors (F12)

## Scripts Reference

```bash
npm run dev          # Start dev server
npm run build        # Build production
npm run preview      # Preview build
npm run lint         # Check code quality
npm run type-check   # Check TypeScript
npm run format       # Format code
```

## File Structure

```
frontend/
├── src/
│   ├── pages/          # Page components
│   ├── components/     # UI components
│   ├── hooks/          # Custom hooks
│   ├── store/          # State management
│   ├── types/          # Type definitions
│   ├── utils/          # Utilities
│   └── App.tsx         # Main app
├── public/             # Static files
├── package.json        # Dependencies
├── vite.config.ts      # Vite config
└── README.md           # Documentation
```

---

**Ready to go! Happy recruiting! 🎉**

Questions? Check the docs or open an issue.
