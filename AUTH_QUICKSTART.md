# Authentication System - Quick Start Guide

## 🚀 Quick Start (5 Minutes)

### Prerequisites
✅ Backend running on http://localhost:8000  
✅ Frontend running on http://localhost:5173  
✅ Super Admin created (admin@recruitai.com / Admin@123)

### Test the Complete Flow

#### 1. View the Homepage (30 seconds)
```
Open: http://localhost:5173/
Expected: Beautiful homepage with "Get Started" and "Login" buttons
```

#### 2. Register a New Recruiter (1 minute)
```
1. Click "Get Started" or navigate to: http://localhost:5173/recruiter/register
2. Fill in the form:
   - Email: yourname@company.com
   - Password: YourPass@123 (must have: 8+ chars, uppercase, lowercase, number)
   - Full Name: Your Name
   - Company: Your Company
   - Designation: Your Title
   - Phone: +1234567890
   - Experience: 5
3. Click "Create Account"
4. Expected: Success screen saying "Account Pending Approval"
```

#### 3. Try to Login as Pending Recruiter (30 seconds)
```
1. Navigate to: http://localhost:5173/recruiter/login
2. Enter your email and password
3. Click "Login"
4. Expected: Yellow warning box - "Your account is awaiting admin approval"
5. Expected: Cannot access dashboard
```

#### 4. Login as Super Admin (1 minute)
```
1. Navigate to: http://localhost:5173/admin/login
2. Email: admin@recruitai.com
3. Password: Admin@123
4. Click "Login"
5. Expected: Redirects to Admin Dashboard
```

#### 5. Approve the Recruiter (1 minute)
```
1. On Admin Dashboard, see stats showing "1 Pending"
2. Click "Pending" tab
3. See your test recruiter in the list
4. Click green "Approve" button
5. Expected: Status changes to "APPROVED" with green badge
```

#### 6. Login as Approved Recruiter (1 minute)
```
1. Logout from admin (if applicable)
2. Navigate to: http://localhost:5173/recruiter/login
3. Enter your recruiter email and password
4. Click "Login"
5. Expected: Redirects to /dashboard
6. Expected: All existing screening features work!
```

## 🎯 Test Credentials

### Super Admin (Pre-created)
```
Email:    admin@recruitai.com
Password: Admin@123
Access:   Admin Dashboard, User Management
```

### Test Recruiter (API-created, Already Approved)
```
Email:    recruiter@test.com
Password: Recruiter@123
Status:   APPROVED
Access:   All screening features
```

## 🔐 Security Features

### Password Requirements
- Minimum 8 characters
- At least 1 uppercase letter
- At least 1 lowercase letter
- At least 1 number
- Examples: `MyPass@123`, `Secure2024!`, `Admin@123`

### Role-Based Access
- **RECRUITER:** Can access screening features after approval
- **SUPER_ADMIN:** Can manage all users, approve/reject/suspend

### Status-Based Access
- **PENDING:** Cannot login, awaiting admin approval
- **APPROVED:** Full access to features
- **REJECTED:** Cannot login, shows rejection reason
- **SUSPENDED:** Cannot login, account suspended

## 🛠️ Admin Dashboard Features

### User Management
1. **View All Users:** See all registered recruiters
2. **Filter by Status:** PENDING, APPROVED, REJECTED, SUSPENDED, ALL
3. **Approve Users:** Grant access to pending recruiters
4. **Reject Users:** Deny access with a reason
5. **Suspend Users:** Temporarily disable access
6. **Reactivate Users:** Re-enable suspended accounts

### Statistics
- Total Recruiters
- Pending Approvals
- Approved Users
- Rejected Users

## 🌐 URLs Reference

### Public Routes (No Auth Required)
```
Homepage:            http://localhost:5173/
Recruiter Register:  http://localhost:5173/recruiter/register
Recruiter Login:     http://localhost:5173/recruiter/login
Admin Login:         http://localhost:5173/admin/login
```

### Protected Recruiter Routes (Requires APPROVED status)
```
Dashboard:           http://localhost:5173/dashboard
Screenings List:     http://localhost:5173/screenings
Create Screening:    http://localhost:5173/screenings/create
Screening Results:   http://localhost:5173/screenings/:id
Candidate Detail:    http://localhost:5173/candidates/:id
Compare Candidates:  http://localhost:5173/screenings/:id/compare
Settings:            http://localhost:5173/settings
```

### Protected Admin Routes (Requires SUPER_ADMIN role)
```
Admin Dashboard:     http://localhost:5173/admin/dashboard
```

## 🧪 Test Scenarios

### Test 1: Pending User Cannot Access Dashboard
```
1. Register new user
2. Try to access: http://localhost:5173/dashboard
3. Expected: Redirected to login
4. Login with new user
5. Expected: Shows "pending approval" warning
6. Try to access dashboard URL directly
7. Expected: Shows 403 error (not authorized)
```

### Test 2: Recruiter Cannot Access Admin Dashboard
```
1. Login as approved recruiter
2. Try to access: http://localhost:5173/admin/dashboard
3. Expected: Shows 403 Forbidden error
```

### Test 3: Rejected User Experience
```
1. Admin rejects a pending user with reason: "Incomplete profile"
2. User tries to login
3. Expected: Red error box showing: "Your account has been rejected: Incomplete profile"
```

### Test 4: Session Persistence
```
1. Login as recruiter
2. Navigate around the app
3. Close browser
4. Reopen and visit dashboard
5. Expected: Still logged in (token in localStorage)
```

### Test 5: Logout and Re-login
```
1. Login as recruiter
2. Click logout (if available) or clear localStorage
3. Try to access dashboard
4. Expected: Redirected to login page
5. Login again
6. Expected: Access granted
```

## 🐛 Troubleshooting

### Backend Not Running
```powershell
cd "c:\Users\kesha\Downloads\New folder (3)"
.\venv\Scripts\Activate.ps1
python run.py
```

### Frontend Not Running
```powershell
cd "c:\Users\kesha\Downloads\New folder (3)\frontend"
npm run dev
```

### Clear Auth State (Logout)
```javascript
// In browser console:
localStorage.removeItem('auth_token');
localStorage.removeItem('user');
location.reload();
```

### Check Backend Auth Routes
```
Visit: http://localhost:8000/docs
Look for: /api/auth/ endpoints
```

### Database Issues
```powershell
# Recreate Super Admin
cd "c:\Users\kesha\Downloads\New folder (3)"
.\venv\Scripts\Activate.ps1
python create_admin.py
```

## ✅ Success Indicators

### Backend Health
- ✅ Server running on port 8000
- ✅ No errors in console
- ✅ /api/auth/login returns 200 or 403 (not 500)

### Frontend Health
- ✅ Dev server running on port 5173
- ✅ No console errors on homepage
- ✅ Login form displays correctly
- ✅ Registration form displays correctly

### Authentication Working
- ✅ Login returns JWT token
- ✅ Protected routes redirect to login
- ✅ Pending users blocked from access
- ✅ Approved users can access dashboard
- ✅ Admin can view and manage users

## 📚 Next Steps

1. **Complete Manual Testing:** Go through all test scenarios above
2. **Test Existing Features:** Verify screening workflow still works
3. **User Acceptance Testing:** Have stakeholders test the flow
4. **Production Prep:** Update JWT_SECRET_KEY in .env for production
5. **Documentation:** Share this guide with your team

## 🎉 You're Done!

If you can complete steps 1-6 in the Quick Start section above, your authentication system is fully functional and ready to use!

---

**Need Help?** Check AUTHENTICATION_TEST_RESULTS.md for detailed test results and API examples.
