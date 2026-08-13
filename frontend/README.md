# RecruitAI Frontend

Advanced React-based frontend for the RecruitAI resume screening system. Built with TypeScript, Tailwind CSS, Vite, and modern React practices.

## 🎯 Features

### Core Features
- **Dashboard**: Overview of all screenings with key metrics
- **Screening Management**: Create, view, and manage job screenings
- **Resume Upload**: Drag-and-drop interface for batch resume uploads
- **Candidate Results**: Ranked candidate list with detailed scoring
- **Candidate Details**: Comprehensive candidate profiles with skill assessment
- **Candidate Comparison**: Side-by-side comparison of 2-4 candidates
- **Advanced Analytics**: Charts, graphs, and progress indicators

### User Experience
- **Responsive Design**: Mobile, tablet, and desktop optimized
- **Real-time Notifications**: Toast notifications for user actions
- **Loading States**: Smooth loading indicators and spinners
- **Error Handling**: Graceful error messages and recovery
- **State Management**: Zustand for global state
- **Type Safety**: Full TypeScript support

### Visualizations
- **Bar Charts**: Score breakdown visualization
- **Pie Charts**: Recommendation distribution
- **Radar Charts**: Multi-dimensional score visualization
- **Progress Indicators**: Circular and linear progress bars
- **Step Progress**: Process flow indicators

## 📦 Installation

### Prerequisites
- Node.js 16+ 
- npm or yarn

### Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Create .env file
cp .env.example .env

# Update API URL if needed
# VITE_API_BASE_URL=http://localhost:8000
```

## 🚀 Development

```bash
# Start development server
npm run dev

# Visit http://localhost:5173
```

The frontend will automatically proxy API requests to the backend at `http://localhost:8000`.

## 🏗️ Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── Layout.tsx      # Main layout wrapper
│   │   ├── Sidebar.tsx     # Navigation sidebar
│   │   ├── Navbar.tsx      # Top navigation bar
│   │   ├── ScoreCard.tsx   # Score display component
│   │   ├── RecommendationBadge.tsx
│   │   ├── LoadingSpinner.tsx
│   │   ├── FileUpload.tsx  # Drag-drop file upload
│   │   ├── Charts.tsx      # Recharts visualizations
│   │   └── ProgressIndicator.tsx
│   │
│   ├── pages/              # Page components
│   │   ├── Dashboard.tsx   # Main dashboard
│   │   ├── CreateScreening.tsx
│   │   ├── UploadResumes.tsx
│   │   ├── ScreeningResults.tsx
│   │   ├── Screenings.tsx  # Screenings list
│   │   ├── CandidateDetail.tsx
│   │   ├── ComparisonView.tsx
│   │   ├── Settings.tsx    # Application settings
│   │   └── NotFound.tsx    # 404 page
│   │
│   ├── hooks/              # Custom React hooks
│   │   └── useApi.ts       # API data fetching hooks
│   │
│   ├── store/              # Zustand state management
│   │   └── index.ts        # Global app state
│   │
│   ├── types/              # TypeScript type definitions
│   │   └── index.ts        # All type interfaces
│   │
│   ├── utils/              # Utility functions
│   │   ├── api.ts          # API client (axios)
│   │   ├── constants.ts    # App constants
│   │   └── helpers.ts      # Helper functions
│   │
│   ├── App.tsx             # Main app component
│   ├── main.tsx            # Entry point
│   └── index.css           # Global styles
│
├── index.html              # HTML template
├── tailwind.config.js      # Tailwind configuration
├── vite.config.ts          # Vite configuration
├── tsconfig.json           # TypeScript configuration
├── package.json            # Dependencies
└── README.md               # This file
```

## 🎨 Design System

### Colors
- **Primary**: Sky Blue (`#0ea5e9`)
- **Success**: Green (`#22c55e`)
- **Warning**: Amber (`#f59e0b`)
- **Danger**: Red (`#ef4444`)

### Typography
- **Font**: Inter (body), Fira Code (mono)
- **Sizes**: sm (12px) → lg (24px)

### Components
All components use Tailwind CSS for styling with consistent spacing and sizing.

## 🔌 API Integration

### Base Configuration
```typescript
// Default API URL
http://localhost:8000

// Configurable in .env
VITE_API_BASE_URL=http://localhost:8000
```

### API Endpoints Used

**Screenings**
- `POST /api/screenings` - Create screening
- `GET /api/screenings` - List screenings
- `GET /api/screenings/{id}` - Get screening details
- `POST /api/screenings/{id}/analyze` - Analyze with resumes

**Candidates**
- `GET /api/candidates/{id}` - Get candidate details
- `GET /api/candidates/{id}/evidence` - Get evidence
- `POST /api/candidates/compare` - Compare candidates

### Error Handling
- Automatic 401 redirect to login on authentication failure
- Toast notifications for user feedback
- Detailed error logging in console

## 🛠️ Technologies

| Technology | Purpose |
|-----------|---------|
| **React 18** | UI framework |
| **TypeScript** | Type safety |
| **Vite** | Build tool |
| **Tailwind CSS** | Styling |
| **React Router** | Navigation |
| **Zustand** | State management |
| **Axios** | HTTP client |
| **Recharts** | Charts & graphs |
| **React Hot Toast** | Notifications |
| **React Dropzone** | File uploads |
| **Framer Motion** | Animations |
| **React Icons** | Icon library |

## 📱 Responsive Design

- **Mobile**: < 640px (full-width, stacked layout)
- **Tablet**: 640px - 1024px (adjusted columns)
- **Desktop**: > 1024px (full layout)

## 🔒 Security

- API requests include authentication headers (Bearer token support)
- Environment variables protect sensitive data
- Input validation on forms
- XSS protection through React

## 📊 State Management

Using Zustand for global state:
- Current screening
- Selected candidate
- Candidate comparison list
- UI state (sidebar, filters)
- Loading and error states

## 🧪 Testing

```bash
# Run linting
npm run lint

# Type checking
npm run type-check

# Format code
npm run format
```

## 📈 Performance

- Code splitting with route-based lazy loading
- Image optimization
- CSS-in-JS with Tailwind (optimized bundle)
- Efficient re-renders with React.memo where needed

## 🚀 Deployment

### Build Artifact
```bash
npm run build
# Creates: dist/ folder ready for deployment
```

### Deployment Targets
- Vercel
- Netlify
- AWS S3 + CloudFront
- GitHub Pages
- Docker

### Environment Variables
Set these in your deployment platform:
```
VITE_API_BASE_URL=https://api.recruitai.com
VITE_LOG_LEVEL=info
```

## 📝 Code Style

- ESLint with TypeScript support
- Prettier for formatting
- Consistent component naming (PascalCase)
- Clear folder organization

## 🔄 Development Workflow

```bash
# 1. Install dependencies
npm install

# 2. Start dev server
npm run dev

# 3. Make changes
# (Hot module replacement will reload automatically)

# 4. Test in browser
# http://localhost:5173

# 5. Build for production
npm run build

# 6. Preview production
npm run preview
```

## 🐛 Troubleshooting

### API Connection Issues
- Ensure backend is running on `http://localhost:8000`
- Check `VITE_API_BASE_URL` in `.env`
- Check browser console for CORS errors

### Build Errors
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
npm run build
```

### Type Errors
```bash
# Run type checker
npm run type-check
```

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)
- [Tailwind CSS](https://tailwindcss.com)
- [Vite Guide](https://vitejs.dev)
- [Zustand Documentation](https://github.com/pmndrs/zustand)

## 📄 License

MIT License - See LICENSE file

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Ensure types are correct: `npm run type-check`
4. Build successfully: `npm run build`
5. Submit PR

## 📞 Support

For issues or questions:
- Check existing GitHub issues
- Review the ARCHITECTURE.md
- Contact the RecruitAI team

---

**Built with ❤️ for RecruitAI**

*Last Updated: 2024*
