# 🚀 Complete API Testing Guide via Swagger UI

Access the interactive API documentation at: **http://localhost:8000/docs**

## 🔑 Test Credentials
```
Admin: admin / pass123
Manager: sarah.johnson / pass123
Agent: mike.chen / pass123
Agent: emma.davis / pass123
```

## 📋 Step-by-Step Testing Guide

### 1. 🔐 **Authentication First** (Required for most endpoints)

**🎯 Test Login:**
1. Navigate to `Authentication` section
2. Click on `POST /api/auth/login`
3. Click `Try it out`
4. Enter request body:
```json
{
  "username": "admin",
  "password": "pass123"
}
```
5. Click `Execute`
6. **Copy the `access_token` from the response** - you'll need this!

**🔒 Authorize All Requests:**
1. Click the `Authorize` button at the top of the page
2. Enter: `Bearer YOUR_ACCESS_TOKEN_HERE`
3. Click `Authorize`
4. Now all protected endpoints will work!

---

### 2. 👥 **Customer Management Testing**

**📝 Get All Customers:**
- `GET /api/customers/` - View all customers with filtering options
- Try with query parameters:
  - `status=ACTIVE`
  - `type=INDIVIDUAL`
  - `search=John`

**👤 Get Customer by ID:**
- `GET /api/customers/{customer_id}` - Use ID: `1` (John Smith)

**➕ Create New Customer:**
```json
{
  "customer_number": "CUST-TEST-001",
  "type": "INDIVIDUAL",
  "status": "ACTIVE",
  "first_name": "Test",
  "last_name": "Customer",
  "email": "test@example.com",
  "phone_primary": "+1-555-TEST",
  "address_line1": "123 Test Street",
  "city": "Test City",
  "state": "CA",
  "zip_code": "12345",
  "country": "USA",
  "preferred_contact_method": "email",
  "is_vip": false
}
```

**📊 Customer Relationships:**
- `GET /api/customers/{customer_id}/policies` - View customer's policies
- `GET /api/customers/{customer_id}/claims` - View customer's claims

---

### 3. 📋 **Policy Management Testing**

**📜 Get All Policies:**
- `GET /api/policies/` - View all policies
- Try filters: `status=ACTIVE`, `type=AUTO`

**🏠 Get Policy by ID:**
- `GET /api/policies/{policy_id}` - Use ID: `1` (Auto policy)

**✅ Policy Business Logic:**
- `PUT /api/policies/{policy_id}/approve` - Approve policy ID: `5`
- `PUT /api/policies/{policy_id}/cancel` - Cancel a policy
- `GET /api/policies/expiring` - Get expiring policies

**➕ Create New Policy:**
```json
{
  "policy_number": "TEST-POL-001",
  "customer_id": 1,
  "type": "AUTO",
  "status": "PENDING",
  "product_name": "Test Auto Insurance",
  "description": "Test policy",
  "coverage_amount": 50000.00,
  "deductible": 500.00,
  "premium_amount": 1000.00,
  "payment_frequency": "MONTHLY",
  "effective_date": "2025-01-01",
  "expiration_date": "2026-01-01",
  "is_auto_renew": true
}
```

---

### 4. 🏥 **Claims Management Testing**

**📋 Get All Claims:**
- `GET /api/claims/` - View all claims
- Try filters: `status=UNDER_REVIEW`, `priority=HIGH`

**🔍 Get Claim by ID:**
- `GET /api/claims/{claim_id}` - Use ID: `1` (Auto accident claim)

**⚡ Claims Business Logic:**
- `PUT /api/claims/{claim_id}/approve` - Approve claim with body:
```json
{
  "approved_amount": 5000.00,
  "notes": "Approved after review"
}
```
- `PUT /api/claims/{claim_id}/deny` - Deny a claim
- `GET /api/claims/urgent` - Get urgent claims

**➕ Create New Claim:**
```json
{
  "claim_number": "CLM-TEST-001",
  "customer_id": 1,
  "policy_id": 1,
  "type": "ACCIDENT",
  "status": "SUBMITTED",
  "priority": "MEDIUM",
  "incident_date": "2025-10-15",
  "incident_description": "Test incident description",
  "incident_location": "Test location",
  "claimed_amount": 3000.00,
  "reported_date": "2025-10-16",
  "photos_available": false
}
```

---

### 5. 💬 **Chat System Testing**

**📞 Get All Chat Sessions:**
- `GET /api/chat/sessions` - View all chat sessions
- Try filter: `status=ACTIVE`

**🗨️ Get Session Messages:**
- `GET /api/chat/sessions/{session_id}/messages` - Use ID: `1`

**🤖 Send AI Message:**
- `POST /api/chat/sessions/{session_id}/message` with body:
```json
{
  "message": "Hello, I need help with my policy",
  "sender_name": "Test Customer"
}
```

**⬆️ Escalate to Human:**
- `PUT /api/chat/sessions/{session_id}/escalate` - Use ID: `3`

**➕ Create New Chat Session:**
```json
{
  "customer_id": 1,
  "subject": "Test Support Request",
  "category": "support",
  "priority": "medium",
  "channel": "web",
  "language": "en"
}
```

---

### 6. 👨‍💼 **User Management Testing** (Admin Only)

**👥 Get All Users:**
- `GET /api/users/` - View all system users

**📊 User Analytics:**
- `GET /api/users/roles/summary` - Get role distribution
- `GET /api/users/{user_id}/activity` - Get user activity

**👤 User Management:**
- `PUT /api/users/{user_id}/activate` - Activate user ID: `5`
- `PUT /api/users/{user_id}/deactivate` - Deactivate a user

---

## 🧪 **Advanced Testing Scenarios**

### Scenario 1: Complete Customer Journey
1. Create a new customer
2. Create a policy for that customer
3. Create a claim for that policy
4. Approve the claim
5. Check audit logs

### Scenario 2: Policy Lifecycle
1. Get pending policies
2. Approve a policy
3. Check expiring policies
4. Cancel an expired policy

### Scenario 3: Claims Processing
1. Get urgent claims
2. Approve a high-value claim
3. Deny a fraudulent claim
4. Check claim statistics

### Scenario 4: Chat Support Flow
1. Create a new chat session
2. Send customer message
3. Get AI response
4. Escalate to human agent
5. Resolve the session

---

## 🔍 **What to Look For**

✅ **Successful Responses:**
- Status codes: 200, 201, 204
- Proper JSON structure
- Correct data relationships
- Audit trail creation

❌ **Error Testing:**
- Try invalid IDs (999)
- Test without authentication
- Submit incomplete data
- Test role permissions

## 📊 **Response Examples**

**Login Response:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "admin",
    "role": "ADMIN"
  }
}
```

**Customer Response:**
```json
{
  "id": 1,
  "customer_number": "CUST-2024-001",
  "first_name": "John",
  "last_name": "Smith",
  "email": "john.smith@email.com",
  "status": "ACTIVE",
  "is_vip": true
}
```

---

## 🛠️ **Troubleshooting**

**🚫 401 Unauthorized:**
- Make sure you've authenticated with `Authorize` button
- Check if token is still valid (24 hours expiry)

**🚫 403 Forbidden:**
- User doesn't have required role permissions
- Try with admin account

**🚫 422 Validation Error:**
- Check required fields in request body
- Verify data types and formats

**🚫 500 Internal Server Error:**
- Check server logs in terminal
- Verify database connectivity

---

## 📈 **Testing Checklist**

- [ ] Authentication (login/logout)
- [ ] Customer CRUD operations
- [ ] Policy lifecycle management
- [ ] Claims processing workflow
- [ ] Chat system functionality
- [ ] User management (admin only)
- [ ] Error handling
- [ ] Role-based access control
- [ ] Data validation
- [ ] Audit logging

---

🎉 **You now have a complete, production-ready insurance CRM API!**