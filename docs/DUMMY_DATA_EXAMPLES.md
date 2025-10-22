# Database Models and Dummy Data Examples

## Overview

This document provides comprehensive examples of dummy data for all database models in the AI-powered insurance CRM system. The data demonstrates realistic scenarios and relationships between different entities.

## Table of Contents

1. [Users](#users)
2. [Customers](#customers) 
3. [Policies](#policies)
4. [Claims](#claims)
5. [Chat Sessions & Messages](#chat-sessions--messages)
6. [Documents](#documents)
7. [Audit Logs](#audit-logs)
8. [Relationships](#relationships)

---

## Users

**5 sample users** with different roles and departments:

| ID | Username | Role | Department | Status | Email |
|----|----------|------|------------|--------|-------|
| 1 | admin | ADMIN | IT | ACTIVE | admin@insurancecrm.com |
| 2 | sarah.johnson | MANAGER | Customer Service | ACTIVE | sarah.johnson@insurancecrm.com |
| 3 | mike.chen | AGENT | Claims | ACTIVE | mike.chen@insurancecrm.com |
| 4 | emma.davis | AGENT | Underwriting | ACTIVE | emma.davis@insurancecrm.com |
| 5 | alex.rodriguez | VIEWER | Audit | INACTIVE | alex.rodriguez@insurancecrm.com |

**User Roles:**
- `ADMIN`: Full system access
- `MANAGER`: Team management and oversight
- `AGENT`: Day-to-day operations
- `VIEWER`: Read-only access

---

## Customers

**5 sample customers** representing different customer types:

### Individual Customers

**John Smith (CUST-2024-001)**
- Type: Individual, Status: Active, VIP: Yes
- DOB: 1985-06-15, Credit Score: 750
- Address: 123 Main Street, Apt 4B, New York, NY 10001
- Contact: john.smith@email.com, +1-555-1001
- Notes: "Excellent payment history. Preferred customer."

**Maria Garcia (CUST-2024-002)**
- Type: Individual, Status: Active, VIP: No
- DOB: 1990-03-22, Credit Score: 720
- Address: 456 Oak Avenue, Los Angeles, CA 90210
- Contact: maria.garcia@email.com, +1-555-2001
- Source: Referral

**Sarah Wilson (CUST-2024-004)**
- Type: Individual, Status: Prospect, VIP: No
- DOB: 1988-07-30, Credit Score: 680
- Address: 321 Pine Street, Seattle, WA 98101
- Contact: sarah.wilson@email.com, +1-555-4001
- Source: Social Media

### Business Customers

**TechStartup Inc. (CUST-2024-003)**
- Type: Business, Status: Active, VIP: Yes
- Contact: David Johnson, david@techstartup.com
- Business: TechStartup Inc., Technology Industry
- Annual Revenue: $2,500,000
- Address: 789 Business Park Drive, Austin, TX 78701

**MegaCorp Industries (CUST-2024-005)**
- Type: Corporate, Status: Active, VIP: Yes
- Contact: Robert Brown, rbrown@megacorp.com
- Business: MegaCorp Industries, Manufacturing
- Annual Revenue: $50,000,000
- Address: 1000 Corporate Plaza, Suite 500, Chicago, IL 60601

---

## Policies

**6 sample policies** covering various insurance types:

### Auto Insurance
- **Policy**: AUTO-2024-001 (John Smith)
- Coverage: $100,000, Deductible: $500
- Premium: $1,200/year (Monthly payments)
- Status: Active, Risk Score: 25

### Home Insurance
- **Policy**: HOME-2024-001 (John Smith)
- Coverage: $500,000, Deductible: $1,000
- Premium: $1,800/year (Annual payment)
- Status: Active, Special: Jewelry coverage $25,000

### Life Insurance
- **Policy**: LIFE-2024-001 (Maria Garcia)
- Coverage: $250,000 Term Life (20 years)
- Premium: $450/quarter
- Status: Active, Expires: 2044

### Business Insurance
- **Policy**: BUS-2024-001 (TechStartup Inc.)
- Coverage: $2,000,000 General Liability
- Premium: $8,500 (Semi-annual)
- Status: Active, Includes cyber coverage

### Health Insurance
- **Policy**: HEALTH-2024-001 (Sarah Wilson)
- Coverage: $50,000, Deductible: $2,500
- Premium: $650/month
- Status: Pending approval

### Umbrella Insurance
- **Policy**: UMB-2024-001 (MegaCorp Industries)
- Coverage: $10,000,000 Excess Liability
- Premium: $25,000/year
- Status: Active, Worldwide coverage

---

## Claims

**5 sample claims** in various stages:

### Closed Claims

**Auto Accident (CLM-2024-001)**
- Customer: John Smith, Policy: AUTO-2024-001
- Type: Accident, Priority: Medium
- Incident: Rear-end collision, Aug 15, 2024
- Claimed: $8,500, Settled: $7,300
- Status: Closed, Adjuster: Jennifer Adams

**Home Fire (CLM-2024-002)**
- Customer: John Smith, Policy: HOME-2024-001
- Type: Fire, Priority: High
- Incident: Kitchen fire from faulty wiring
- Claimed: $45,000, Approved: $41,000
- Status: Approved, Adjuster: Michael Torres

### Active Claims

**Medical Review (CLM-2024-003)**
- Customer: Maria Garcia, Policy: LIFE-2024-001
- Type: Medical, Priority: Medium
- Status: Under Review, Adjuster: Lisa Rodriguez
- Claimed: $5,000

**Business Liability (CLM-2024-004)**
- Customer: TechStartup Inc., Policy: BUS-2024-001
- Type: Liability, Priority: High
- Incident: Software bug caused client data loss
- Status: Investigating, Claimed: $150,000

**Warehouse Fire (CLM-2024-005)**
- Customer: MegaCorp Industries, Policy: UMB-2024-001
- Type: Property Damage, Priority: Urgent
- Incident: Warehouse fire, Oct 12, 2024
- Status: Pending Documents, Claimed: $2,500,000

---

## Chat Sessions & Messages

**3 sample chat sessions** with 10 messages total:

### Session 1: Claim Status Inquiry
- **Customer**: John Smith
- **Status**: Resolved, Duration: 13 minutes
- **Satisfaction**: 4/5 stars
- **Messages**: 4 messages (User → AI → AI → User)
- **Topic**: Checking status of auto claim CLM-2024-001

### Session 2: Policy Questions
- **Customer**: Maria Garcia
- **Agent**: Mike Chen (escalated from AI)
- **Status**: Closed, Duration: 40 minutes
- **Satisfaction**: 5/5 stars
- **Topic**: Life insurance beneficiary updates

### Session 3: Quote Request (Active)
- **Guest**: Jennifer Thompson
- **Status**: Active (ongoing)
- **Category**: Sales
- **Topic**: Home insurance quote request
- **Started**: Oct 17, Last activity: Oct 19

---

## Documents

**5 sample documents** of various types:

### Claim Documents

**Accident Photos (DOC-2024-001)**
- Type: Photo, Status: Verified
- File: accident_scene_001.jpg (2MB)
- Related: John Smith, Auto Claim
- AI Analysis: "Significant front-end damage consistent with collision"

**Police Report (DOC-2024-002)**
- Type: Police Report, Status: Verified
- File: police_report_NYPD_2024_081501.pdf (1.5MB)
- Confidential: Yes, Access: Restricted
- OCR Text: Extracted and analyzed

**Fire Damage Appraisal (DOC-2024-003)**
- Type: Appraisal, Status: Verified
- File: fire_damage_appraisal_2024.pdf (3MB)
- Related: John Smith, Home Claim
- Professional assessment of kitchen fire damage

### Policy Documents

**Medical Records (DOC-2024-004)**
- Type: Medical Record, Status: Processing
- File: medical_records_2024_10.pdf (2.5MB)
- Related: Maria Garcia, Life Policy
- Confidential: Yes, Under medical review

**Business Policy Contract (DOC-2024-005)**
- Type: Contract, Status: Verified
- File: business_liability_policy_2024.pdf (1.8MB)
- Related: TechStartup Inc., Business Policy
- All signatures verified

---

## Audit Logs

**8 sample audit entries** tracking system activity:

### Authentication Events
- Admin login (Success)
- Inactive user login attempt (Failed)

### Data Modifications
- Claim status update (CLM-2024-001 closed)
- New customer creation (Sarah Wilson)
- Policy approval (HEALTH-2024-001)

### Access Events
- Confidential document access (Police report)
- Chat session escalation

### System Events
- Automated database backup

---

## Relationships

### Customer → Policies
- **John Smith**: 2 policies (Auto + Home)
- **Maria Garcia**: 1 policy (Life)
- **TechStartup Inc.**: 1 policy (Business)
- **Sarah Wilson**: 1 policy (Health - Pending)
- **MegaCorp Industries**: 1 policy (Umbrella)

### Policies → Claims
- **AUTO-2024-001**: 1 claim (Closed)
- **HOME-2024-001**: 1 claim (Approved)
- **LIFE-2024-001**: 1 claim (Under Review)
- **BUS-2024-001**: 1 claim (Investigating)
- **UMB-2024-001**: 1 claim (Pending Docs)

### Customers → Chat Sessions
- **John Smith**: 1 session (Resolved)
- **Maria Garcia**: 1 session (Closed)
- **Guest User**: 1 session (Active)

### Claims → Documents
- **CLM-2024-001**: 2 documents (Photo + Police Report)
- **CLM-2024-002**: 1 document (Appraisal)

---

## Usage Instructions

### Seeding the Database

```python
# Run the seeding script
python app/scripts/seed_database.py

# Or import and use functions
from app.scripts.seed_database import seed_all_data
seed_all_data()
```

### Default Login Credentials

All users have the default password: `password123`

- **admin** / password123 (Full access)
- **sarah.johnson** / password123 (Manager)
- **mike.chen** / password123 (Claims agent)
- **emma.davis** / password123 (Underwriting agent)

### API Testing Examples

```bash
# Get all customers
GET /api/customers

# Get customer with policies
GET /api/customers/1?include_policies=true

# Get active claims
GET /api/claims?status=investigating

# Get chat session with messages
GET /api/chat/sessions/1?include_messages=true
```

This dummy data provides a comprehensive foundation for testing all aspects of the AI-powered insurance CRM system, from basic CRUD operations to complex business workflows involving multiple entities and relationships.