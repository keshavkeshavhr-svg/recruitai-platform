# 🔐 Demo Credentials

## Test Accounts for RecruitAI Platform

Use these credentials to test the authentication system and explore the platform.

---

## 🛡️ Super Admin Account

### Admin Portal Access
- **URL:** http://localhost:5173/admin/login
- **Email:** `admin@recruitai.com`
- **Password:** `Admin@123`
- **Role:** SUPER_ADMIN
- **Status:** APPROVED

### What You Can Do:
- ✅ View all registered recruiters
- ✅ Approve pending recruiter accounts
- ✅ Reject recruiter applications with reasons
- ✅ Suspend active recruiter accounts
- ✅ Reactivate suspended accounts
- ✅ View user statistics and analytics

---

## 👔 Recruiter Account (Approved)

### Recruiter Portal Access
- **URL:** http://localhost:5173/recruiter/login
- **Email:** `recruiter@test.com`
- **Password:** `Recruiter@123`
- **Role:** RECRUITER
- **Status:** APPROVED ✅

### What You Can Do:
- ✅ Create job screenings
- ✅ Upload candidate resumes
- ✅ View AI-powered screening results
- ✅ Compare candidates
- ✅ View detailed candidate profiles
- ✅ Export and download results

---

## 👔 Your Registered Account

### Your Account (Pending Approval)
- **URL:** http://localhost:5173/recruiter/login
- **Email:** `keshavkeshavhr@gmail.com`
- **Password:** (Whatever you registered with)
- **Role:** RECRUITER
- **Status:** PENDING ⏳

### To Get Access:
1. Login as Super Admin (credentials above)
2. Go to Admin Dashboard
3. Find your account in "Pending" tab
4. Click "Approve" button
5. Now you can login with your account!

---

## 🎯 Quick Test Flow

### 1. Test Admin Workflow (2 minutes)

```
Step 1: Login as Admin
→ Go to: http://localhost:5173/admin/login
→ Email: admin@recruitai.com
→ Password: Admin@123

Step 2: View Dashboard
→ See stats: Total, Pending, Approved, Rejected
→ See your pending account (keshavkeshavhr@gmail.com)

Step 3: Approve Your Account
→ Click "Pending" tab
→ Find: keshavkeshavhr@gmail.com
→ Click green "Approve" button
→ Status changes to APPROVED ✅

Step 4: Logout
→ Logout from admin portal
```

### 2. Test Recruiter Workflow (5 minutes)

```
Step 1: Login as Recruiter
→ Go to: http://localhost:5173/recruiter/login
→ Email: recruiter@test.com (or your approved email)
→ Password: Recruiter@123 (or your password)

Step 2: View Dashboard
→ See screening statistics
→ View recent screenings

Step 3: Create a Screening
→ Click "New Screening" or "Create Screening"
→ Fill in job details
→ Add required skills
→ Save screening

Step 4: Upload Resumes
→ Upload PDF or DOCX resumes
→ Wait for AI processing
→ View ranked results

Step 5: Review Candidates
→ See candidate scores (0-100)
→ View detailed analysis
→ Compare top candidates
→ Make hiring decisions
```

### 3. Test Pending Account (1 minute)

```
Step 1: Register New Account
→ Go to: http://localhost:5173/recruiter/register
→ Fill in all details
→ Submit registration

Step 2: Try to Login
→ Should see yellow warning: "Account pending approval"
→ Cannot access dashboard until approved

Step 3: Admin Approves
→ Login as admin
→ Approve the new account

Step 4: Login Again
→ Now can access dashboard ✅
```

---

## 🔑 Password Requirements

When creating new accounts, passwords must have:
- ✅ At least 8 characters
- ✅ At least 1 uppercase letter
- ✅ At least 1 lowercase letter
- ✅ At least 1 number

### Valid Password Examples:
- `Admin@123`
- `Recruiter@123`
- `MyPass2024!`
- `Secure#123`
- `Test@1234`

### Invalid Password Examples:
- ❌ `password` (no uppercase, no number)
- ❌ `PASSWORD123` (no lowercase)
- ❌ `MyPassword` (no number)
- ❌ `Pass123` (too short)

---

## 🎭 Account Status Types

### PENDING ⏳
- **Description:** Account awaiting admin approval
- **Access:** Cannot login to dashboard
- **Message:** Yellow warning about pending approval
- **Action:** Admin must approve

### APPROVED ✅
- **Description:** Active account with full access
- **Access:** Full access to all features
- **Message:** None (login successful)
- **Action:** Can use all platform features

### REJECTED ❌
- **Description:** Account application denied
- **Access:** Cannot login
- **Message:** Red error with rejection reason
- **Action:** Contact admin or register again

### SUSPENDED 🚫
- **Description:** Account temporarily disabled
- **Access:** Cannot login
- **Message:** Red error about suspension
- **Action:** Contact admin to reactivate

---

## 🌐 Login URLs

### For Recruiters:
- **Homepage:** http://localhost:5173/
- **Register:** http://localhost:5173/recruiter/register
- **Login:** http://localhost:5173/recruiter/login
- **Dashboard:** http://localhost:5173/dashboard (after login)

### For Super Admin:
- **Login:** http://localhost:5173/admin/login
- **Dashboard:** http://localhost:5173/admin/dashboard (after login)

---

## 📱 Demo Scenarios

### Scenario 1: First Time User
1. Visit homepage
2. Click "Get Started" or "Register"
3. Fill registration form
4. See "Pending Approval" success message
5. Try to login → blocked with pending message
6. Wait for admin approval
7. Login successfully after approval

### Scenario 2: Admin Managing Users
1. Login as admin
2. View pending users
3. Approve some, reject others
4. Suspend a problematic user
5. Reactivate suspended user
6. View statistics

### Scenario 3: Recruiter Using Platform
1. Login as approved recruiter
2. Create job screening
3. Upload candidate resumes
4. View AI-generated rankings
5. Compare top candidates
6. Export results

---

## 🔒 Security Notes

### For Production:
- ⚠️ Change default admin password immediately
- ⚠️ Use strong, unique passwords
- ⚠️ Enable 2FA (when implemented)
- ⚠️ Regularly review user access
- ⚠️ Monitor failed login attempts
- ⚠️ Set up password expiration policies

### Current Setup (Development):
- ✅ Passwords hashed with bcrypt
- ✅ JWT tokens for authentication
- ✅ Role-based access control
- ✅ Status-based access control
- ✅ Protected API endpoints
- ✅ Secure cookie handling

---

## 💡 Tips

### For Testing:
- Use incognito/private browsing for multiple accounts
- Clear localStorage between account switches
- Check browser console for errors
- Verify API responses in Network tab

### For Development:
- Admin credentials stored in database
- Recruiter credentials stored in database
- Tokens expire after 24 hours (default)
- Sessions managed via localStorage

---

## 🆘 Troubleshooting

### Can't Login?
1. Check email/password spelling
2. Verify account is APPROVED (not PENDING)
3. Check if account is SUSPENDED
4. Clear browser cache and try again
5. Check backend logs for errors

### Forgot Password?
Currently, password reset is not implemented. To reset:
1. Contact super admin
2. Admin can update password in database
3. Or register a new account

### Account Pending Too Long?
1. Contact super admin
2. Check admin notifications
3. Verify email address is correct
4. Re-register if needed

---

## 📊 Current Database State

### Users Created:
1. **admin@recruitai.com** → SUPER_ADMIN, APPROVED
2. **recruiter@test.com** → RECRUITER, APPROVED
3. **keshavkeshavhr@gmail.com** → RECRUITER, PENDING (needs approval)

### To View All Users:
1. Login as admin
2. Go to admin dashboard
3. View "All Users" tab
4. See complete user list with statuses

---

## 🎬 Video Demo Script

### 1. Homepage Tour (30 seconds)
- Show clean, Claude-inspired design
- Scroll through features
- Click navigation links
- Show register/login buttons

### 2. Registration Demo (1 minute)
- Fill in registration form
- Show password validation
- Submit and see success message
- Show pending approval notice

### 3. Admin Approval (1 minute)
- Login to admin portal
- View pending users
- Approve a user
- Show status change animation

### 4. Recruiter Dashboard (2 minutes)
- Login as approved recruiter
- Create new screening
- Upload sample resumes
- View AI-powered results
- Show candidate ranking

### 5. Admin Management (1 minute)
- Show user statistics
- Filter users by status
- Demonstrate reject/suspend actions
- Show rejection reason modal

---

**Ready to test!** Use the credentials above to explore the complete RecruitAI platform. 🚀

---

## 📝 Notes

- All passwords use the format: `Name@123` for easy testing
- Admin password should be changed in production
- Test accounts can be reset by re-running `create_admin.py`
- Database is SQLite, located at `recruitai.db`

**Last Updated:** August 14, 2026
