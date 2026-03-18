# GHORGS Web UI

**Clean, minimal web dashboard for GitHub organization management**

Built by: `GHORGS.AWG26.01Q`  
Tech Stack: Alpine.js + TailwindCSS + Jinja2  
Backend: FastAPI

---

## Features

✅ **Organization List Page**
- View all configured GitHub organizations
- Real-time search by name/description
- Sort by name, created date, or repository count
- Responsive grid layout (mobile/tablet/desktop)

✅ **Organization Detail Page**
- Full metadata display
- Stats dashboard (repos, members, teams)
- One-click sync with GitHub API
- Formatted timestamps and descriptions

✅ **Interactive Features**
- Search/filter client-side with Alpine.js
- "Sync Now" button for live GitHub data refresh
- Loading states during async operations
- Toast notifications for success/error feedback
- Error boundary pages (404, 500)

✅ **Responsive Design**
- Mobile-first approach
- Breakpoints: 1 column (mobile) → 2 columns (tablet) → 3 columns (desktop)
- GitHub-inspired color scheme
- Accessible navigation and interactions

---

## Directory Structure

```
src/ghorgs_core/ui/
├── __init__.py              # Package initialization with helper functions
├── templates/
│   ├── base.html            # Base layout with CDN links (Tailwind, Alpine)
│   ├── components/
│   │   ├── navbar.html      # Site navigation bar
│   │   ├── loading.html     # Loading spinner component
│   │   └── org_card.html    # Organization card component
│   ├── orgs/
│   │   ├── list.html        # Organization list page
│   │   └── detail.html      # Organization detail page
│   └── errors/
│       ├── 404.html         # Not found page
│       └── 500.html         # Server error page
└── static/
    └── css/
        └── custom.css       # Custom CSS overrides
```

---

## Routes

### UI Routes (HTML Pages)

| Route | Template | Description |
|-------|----------|-------------|
| `/` | `orgs/list.html` | Root - shows organization list |
| `/orgs` | `orgs/list.html` | Organization list with search/sort |
| `/orgs/{login}` | `orgs/detail.html` | Single organization detail page |

### API Routes (JSON)

| Route | Method | Description |
|-------|--------|-------------|
| `/api/orgs` | GET | List all organizations (JSON) |
| `/api/orgs/{login}` | GET | Get single organization (JSON) |
| `/api/orgs/{login}/refresh` | POST | Sync organization with GitHub |

---

## Usage

### 1. Start the Server

```bash
cd packages/ghorgs-core
python -m ghorgs_core.server.app
```

Server runs on: `http://localhost:8000`

### 2. Access the UI

**Organization List:**  
http://localhost:8000/orgs

**Single Organization:**  
http://localhost:8000/orgs/DarienSirius

**API Documentation:**  
http://localhost:8000/docs

### 3. Features in Action

**Search Organizations:**
- Type in the search box to filter by name or description
- Updates instantly (client-side filtering)

**Sort Organizations:**
- Use dropdown to sort by: Name, Created Date, or Repository Count
- Instant client-side sorting

**Sync Organization:**
- Click "Sync" button on any org card
- Fetches latest data from GitHub API
- Updates cache in SQLite
- Shows toast notification on success/error

---

## Templates

### Base Template (`base.html`)

Provides:
- HTML5 doctype
- TailwindCSS 3.4+ from CDN
- Alpine.js 3.13+ from CDN
- Responsive viewport meta tag
- Site navigation
- Main content block
- Footer with agent attribution

All other templates extend this base.

### Organization List (`orgs/list.html`)

Alpine.js component structure:
```javascript
{
  orgs: [],              // All organizations from API
  filtered: [],          // After search/sort applied
  loading: false,        // Loading state
  error: false,          // Error state
  searchQuery: '',       // Search input
  sortBy: 'name',        // Sort field
  toast: {...},          // Toast notification state
  
  fetchOrgs(),           // Fetch from /api/orgs
  syncOrg(orgId),        // Refresh single org
  filterAndSort(),       // Apply search/sort
  showToast(type, msg)   // Show notification
}
```

### Organization Detail (`orgs/detail.html`)

Alpine.js component structure:
```javascript
{
  orgLogin: 'DarienSirius',  // From URL parameter
  org: null,                 // Organization data
  loading: false,
  syncing: false,            // Sync in progress
  error: false,
  
  fetchOrg(),                // Fetch from /api/orgs/{login}
  syncOrg(),                 // Refresh this org
  formatDate(dateStr)        // Format ISO date to readable
}
```

---

## Styling

### TailwindCSS Configuration

Customized Tailwind config in `base.html`:
```javascript
tailwind.config = {
  theme: {
    extend: {
      colors: {
        github: {
          dark: '#0d1117',
          darker: '#010409',
          border: '#30363d',
          blue: '#58a6ff',
        }
      }
    }
  }
}
```

### Custom CSS

Located at: `static/css/custom.css`

Includes:
- Line clamp utility for text truncation
- Font smoothing for better rendering
- Focus visible states for accessibility
- Custom scrollbar styling

---

## Components

### Navbar (`components/navbar.html`)

Features:
- GHORGS logo with GitHub icon
- Site title
- Navigation links (Organizations, API Docs)
- Responsive layout

### Organization Card (`components/org_card.html`)

Shows:
- Organization avatar (with fallback)
- Name and login ID
- Description (truncated to 2 lines)
- Public repos count
- Members count
- "View Details" link
- "Sync" button with loading state

### Loading Spinner (`components/loading.html`)

- Animated spinner
- Customizable message
- Uses `x-cloak` to prevent flash

---

## API Integration

### Data Flow

1. **Page Load**: Alpine.js component initializes
2. **Fetch Data**: Component calls `/api/orgs` or `/api/orgs/{login}`
3. **Render**: Alpine.js reactively updates DOM
4. **User Interaction**: Search/sort/sync triggers client-side logic
5. **Sync Action**: POST to `/api/orgs/{login}/refresh`
6. **Update**: New data replaces old in Alpine.js state

### Error Handling

Client-side:
- Network errors caught and displayed
- Failed API calls show error state with retry button
- Toast notifications for sync errors

Server-side:
- 404 page for unknown routes
- 500 page for server errors
- Graceful fallbacks for missing data

---

## Development

### Adding New Pages

1. Create template in `templates/`
2. Add route in `server/routes/ui.py`
3. Update navbar links if needed
4. Test responsive design

### Modifying Components

Components are in `templates/components/`:
- Edit HTML/Alpine.js directly
- Reload page to see changes
- No build step required (CDN assets)

### Customizing Styles

1. **Inline Tailwind classes**: Edit templates directly
2. **Custom CSS**: Add to `static/css/custom.css`
3. **Tailwind config**: Modify config in `base.html`

---

## Testing

### Manual Testing Checklist

**Organization List Page:**
- [ ] Loads organizations from API
- [ ] Search filters by name/description
- [ ] Sort dropdown changes order
- [ ] Cards display avatar, name, repos, members
- [ ] "Sync" button refreshes single org
- [ ] "Refresh All" button reloads all orgs
- [ ] Empty state shows when no results
- [ ] Error state shows on API failure
- [ ] Toast notifications appear on sync

**Organization Detail Page:**
- [ ] Loads single organization
- [ ] Displays all metadata
- [ ] Stats grid shows correct counts
- [ ] "Sync Now" button updates data
- [ ] Loading state during sync
- [ ] Error handling works
- [ ] "Back to Organizations" link works

**Responsive Design:**
- [ ] Mobile: 1 column grid
- [ ] Tablet: 2 column grid
- [ ] Desktop: 3 column grid
- [ ] Navigation adapts to screen size
- [ ] Cards stack properly on small screens

**Accessibility:**
- [ ] Keyboard navigation works
- [ ] Focus states visible
- [ ] Semantic HTML used
- [ ] ARIA labels present where needed

---

## Configuration

### CDN Versions

**TailwindCSS:** 3.4+ (latest from CDN)  
**Alpine.js:** 3.13.3 (pinned version)

To update versions, edit `templates/base.html`.

### Template Directory

Configured in `ui/__init__.py`:
```python
def get_templates_dir() -> Path:
    return Path(__file__).parent / "templates"
```

Used in `server/routes/ui.py`:
```python
from ghorgs_core.ui import get_templates_dir
templates = Jinja2Templates(directory=str(get_templates_dir()))
```

---

## Architecture Decisions

### Why Alpine.js?

- Lightweight (15KB vs React 40KB+)
- No build step required
- Perfect for dashboard SPAs
- Reactivity without complexity
- Inline with HTML (no separate JS files)

### Why TailwindCSS CDN?

- No build step for MVP
- Instant prototyping
- All utilities available
- Easy to customize inline
- Can migrate to build process later

### Why Jinja2?

- Native FastAPI integration
- Server-side rendering for SEO
- Template inheritance (DRY)
- Familiar syntax for Python devs

### Why This Structure?

- Separation of concerns (components, pages, errors)
- Easy to navigate and maintain
- Scalable for future features
- Minimal dependencies

---

## Future Enhancements

**Phase 2 - Advanced Features:**
- [ ] Real-time updates via WebSockets
- [ ] Batch sync multiple orgs
- [ ] Export data to CSV/JSON
- [ ] Organization comparison view
- [ ] Dark mode toggle

**Phase 3 - Repository Details:**
- [ ] Repository list for each org
- [ ] Repository detail pages
- [ ] Team and member management
- [ ] Workflow status monitoring

**Phase 4 - Production Build:**
- [ ] Migrate to Tailwind CLI build
- [ ] Bundle Alpine.js components
- [ ] Add service worker for offline
- [ ] Performance optimizations

---

## Troubleshooting

### "Templates not found"

Check that `ui/__init__.py` exists and `get_templates_dir()` returns correct path.

### "Alpine.js not working"

Verify CDN link in `base.html` is accessible. Check browser console for errors.

### "API returns 404"

Ensure routes are prefixed with `/api/orgs` not just `/orgs`. Check `app.py` router configuration.

### "Static CSS not loading"

Currently using CDN only. Custom CSS is minimal. Check `base.html` includes `custom.css` if needed.

---

## Attribution

**Agent**: GHORGS.AWG26.01Q  
**Created**: 2026-02-10  
**Epic**: 1.6 - Framework UI  
**Stories**: 1.6.1 (Templates), 1.6.2 (Interactivity)

Built with care for clean, maintainable, accessible web UIs. 🚀
