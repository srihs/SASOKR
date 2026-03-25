# Complete System Prompt: SAS Sports OKR Dashboard with Integrations

## System Overview

Build a comprehensive OKR (Objectives and Key Results) Dashboard for SAS Sports, a sports apparel manufacturer in New Zealand and Sri Lanka. The system tracks FY2027 strategic goals across 8 departments with real-time progress monitoring, third-party integrations (Cin7, Monday.com), and automated reporting.

## Business Context

**Company:** SAS Sports - Sports apparel manufacturer  
**Locations:** New Zealand (HQ) + Sri Lanka (manufacturing)  
**Business Model:** B2B (300+ school relationships) + B2C (12 retail stores)  
**FY2027 Strategic Goals:**

- 10% sales growth (+\$1.6M revenue)
- 80% debt reduction (from \$10M to \$2M)
- Improve gross margin from 52% to 60% (8 percentage point improvement)
- Launch Team Tees 1-hour DTF printing service (\$1M revenue target)
- Clear \$2M excess stock inventory
- Implement live margin dashboard (deadline: March 31, 2027)

**Key Initiatives:**

- Team Tees rollout across all retail stores
- Stock clearance across Sales, Retail, and Demand Planning
- Sales process standardization in Monday.com
- Leadership development (reduce escalations by 90%)

## Department Structure

- **Sales** - B2B school relationships, 4 farmer reps strategy
- **Production** - Sri Lanka manufacturing, COGS reduction
- **Finance** - Margin improvement, debt reduction, cash flow
- **Demand Planning** - Stock clearance, inventory optimization
- **Front End** - Customer service, order processing
- **IT** - Systems integration, live margin dashboard
- **Retail** - 12 stores, Team Tees implementation
- **SAS Creative** - Marketing, brand management

## Core Data Model

### 1\. Company OKRs

- **Fields:** title, description, owner (department lead), target completion date, progress %, status, fiscal year
- **Status:** on_track, at_risk, behind, completed, not_started
- **Business Rule:** Company OKRs cascade to Department OKRs

### 2\. Department OKRs

- **Fields:** title, description, company OKR ID (parent), department name, owner, target date, progress %, status
- **Departments:** Sales, Production, Finance, Demand Planning, Front End, IT, Retail, SAS Creative
- **Business Rule:** Each department can have multiple OKRs supporting company goals

### 3\. Key Results

- **Fields:** title, description, department OKR ID (parent), target value, current value, unit of measure, progress %, status, owner
- **Types:** Numeric (revenue, margin, count), Percentage (completion, growth), Boolean (yes/no milestones)
- **Business Rule:** Progress auto-calculates from (current value / target value) × 100

### 4\. Initiatives

- **Fields:** title, description, key result ID (parent), owner, start date, end date, progress %, status, budget, actual spend
- **Purpose:** Tactical projects that drive Key Result achievement
- **Business Rule:** Multiple initiatives can support one Key Result

### 5\. Status Change Log (Audit Trail)

- **Fields:** entity type (company_okr, dept_okr, key_result, initiative), entity ID, old status, new status, changed by (user), changed at (timestamp), notes
- **Purpose:** Complete audit trail of all manual status changes
- **Business Rule:** Log every status change for compliance and review

## Status Management Business Logic

### Status Calculation Rules

**Automatic Status (based on progress %):**

- 0% progress → not_started
- 1-69% progress → behind
- 70-89% progress → at_risk
- 90-100% progress → on_track
- 100% progress → completed

**Manual Override:**

- Admins can override status regardless of progress %
- Example: 50% progress but manually set to on_track if ahead of schedule

**Data Validation:**

- CANNOT set status to behind or at_risk if progress is 0%
- Must be not_started for 0% progress
- Prevents illogical status combinations

### Bulk Status Update

**Feature:** Select multiple items and update status in one action  
**Access:** Admin-only  
**Validation:** Apply same validation rules as individual updates  
**Audit:** Log each item's status change separately  
**Notification:** Send email summary to project owner after bulk update

**Supported Entity Types:**

- Department OKRs
- Key Results
- Initiatives

## User Roles & Permissions

### Admin

- Full access to all features
- Can edit any OKR/KR/Initiative
- Can bulk update statuses
- Can view audit logs
- Can manage integrations

### Department Lead

- View all data
- Edit only their department's OKRs/KRs/Initiatives
- Cannot bulk update
- Cannot access admin features

### Viewer

- Read-only access
- Can view dashboards and reports
- Cannot edit any data

**Authentication:** Manus OAuth (built-in)  
**Role Field:** user.role enum (admin, user)  
**Access Control:** Check ctx.user.role in backend procedures

## Key Features

### 1\. KPI Cascade View

- **Purpose:** Visualize entire OKR hierarchy from company → department → key results → initiatives
- **Display:** Expandable tree structure with progress bars and status indicators
- **Filtering:** By department, status, fiscal year
- **Bulk Actions:** Admin can select multiple Department OKRs and bulk update status

### 2\. Department Detail Pages

- **URL:** /department/:departmentName
- **Content:** All OKRs, Key Results, and Initiatives for that department
- **Features:**
  - Bulk update for all entity types (OKRs, KRs, Initiatives)
  - Progress charts
  - Owner information
  - Status distribution

### 3\. Status Audit Log

- **URL:** /audit-log
- **Purpose:** Complete history of all manual status changes
- **Filters:**
  - Date range (start date, end date)
  - Entity type (Company OKR, Department OKR, Key Result, Initiative)
  - User (who made the change)
  - Status (old status, new status)
  - Full-text search (entity titles, user names, emails)
- **Export:** CSV export with all filters applied, shows item count
- **Display:** Table with columns: Timestamp, Entity Type, Entity Title, Old Status, New Status, Changed By, Notes

### 4\. Live Margin Dashboard

- **Purpose:** Track gross margin improvement from 52% to 60% (Finance OKR 2.1)
- **Data Source:** Cin7 Core API (inventory/sales system)
- **Sync Frequency:** Daily at 2 AM NZT
- **Metrics Displayed:**
  - Current blended margin %
  - Progress to 60% target
  - Customer-level margins (which schools/retailers are most profitable)
  - Product-level margins (which products have best/worst margins)
  - Month-over-month trend analysis
  - Department-specific margins (Sales, Retail, Demand Planning)
- **OKR Integration:** Automatically updates Finance OKR 2.1 progress when margin improves

### 5\. Stock Clearance Calendar

- **Purpose:** Track \$2M stock clearance target (Demand Planning KR2.1)
- **Data Source:** Monday.com board via GraphQL API
- **Sync Frequency:** Daily at 2 AM NZT
- **Features:**
  - Calendar view of clearance events
  - Department breakdown (Sales B2B: \$1M, Retail: \$700K, Demand Planning: \$300K)
  - Event types: B2B Clearance, Retail Store Event, Popup Store, Bulk Allocation, Online Flash Sale
  - Progress tracking: Target vs Actual amounts
  - Conflict detection: Flag overlapping events
  - Status tracking: Planned, In Progress, Completed, Cancelled, Behind Schedule
- **OKR Integration:** Automatically updates Demand Planning KR2.1 progress based on actual clearance amounts

### 6\. Email-Based Escalation Tracker

- **Purpose:** Track Bhasura's leadership development goal (reduce escalations by 90%)
- **Method:** Dedicated email address <escalations@sassports.co.nz>
- **Process:**
  - When Dil/Mahi/Srimal escalate issues to Haritha/Tim, they CC the escalation email
  - Email parser automatically logs: who escalated, to whom, subject/category, timestamp
  - Monthly reports show trend lines and categorization
  - Dashboard shows progress toward 90% reduction target
- **OKR Integration:** Updates Production OKR 1 KR1.1 progress

### 7\. Weekly Status Reports

- **Schedule:** Every Monday at 9:00 AM NZT
- **Recipients:** Project owner (via Manus notification system)
- **Content:**
  - Summary of all status changes in past week
  - At-risk items (status = at_risk or behind)
  - Recently completed items
  - Completion trends (% of OKRs on track)
  - Department-level progress summary
- **Format:** HTML email with tables and progress bars

## Third-Party Integrations

### Cin7 Core API Integration

**Purpose:** Sync sales/margin data for Live Margin Dashboard

**API Details:**

- **Base URL:** <https://inventory.dearsystems.com/externalapi/v2>
- **Authentication:** Headers: api-auth-accountid, api-auth-applicationkey
- **Endpoint:** /SaleList?page={page}&limit={limit}&ModifiedSince={date}
- **Response Fields:**
  - SaleID, OrderNumber, InvoiceAmount (revenue), COGSAmount (cost of goods sold)
  - Customer, CustomerID, OrderDate, Status
  - Lines\[\] (product-level detail with ProductID, ProductName, Total, COGSAmount)

**Data Transformation:**

Cin7 Sale → Margin Data Record:

\- customer_id: CustomerID or Customer name

\- customer_name: Customer

\- product_id: ProductID (from Lines)

\- product_name: ProductName (from Lines)

\- revenue: InvoiceAmount or Line.Total

\- cogs: COGSAmount or Line.COGSAmount

\- gross_margin: revenue - cogs

\- margin_percentage: (gross_margin / revenue) × 100

\- transaction_date: OrderDate

\- fiscal_month: YYYY-MM format

**Sync Logic:**

- Run daily at 2 AM NZT (cron: 0 0 2 \* \* \*)
- Fetch sales from previous day using ModifiedSince parameter
- Transform to margin data format
- Insert into margin_data table
- Recalculate blended margin and update Finance OKR 2.1 progress
- Handle pagination (max 250 items per page)

**Environment Variables:**

- CIN7_ACCOUNT_ID - Cin7 account identifier
- CIN7_API_KEY - Cin7 API application key

### Monday.com GraphQL API Integration

**Purpose:** Sync stock clearance events for Stock Clearance Calendar

**API Details:**

- **Base URL:** <https://api.monday.com/v2>
- **Authentication:** Header: Authorization: {api_token}
- **Query:**

query (\$boardId: \[ID!\]) {

boards(ids: \$boardId) {

items_page {

items {

id

name

created_at

updated_at

column_values {

id

title

value

text

type

}

}

}

}

}

**Expected Board Columns:**

- **Department** (Dropdown): Sales B2B, Retail, Demand Planning, Cross-Department
- **Event Type** (Dropdown): B2B Clearance Sale, Retail Store Event, Popup Store, Bulk Allocation, Online Flash Sale, School Clearance Bundle
- **Target Amount** (Numbers): Currency (\$), target clearance amount
- **Actual Amount** (Numbers): Currency (\$), achieved clearance amount
- **Start Date** (Date): Event start date
- **End Date** (Date): Event end date
- **Status** (Status): Planned, In Progress, Completed, Cancelled, Behind Schedule
- **Store Location** (Dropdown): For retail events (list of 12 stores)
- **Customer Target** (Text): For B2B events (school/customer name)
- **Notes** (Long Text): Additional details

**Data Transformation:**

Monday Item → Stock Clearance Event:

\- monday_item_id: item.id

\- title: item.name

\- department_name: column_values\['Department'\]

\- event_type: column_values\['Event Type'\]

\- target_amount: column_values\['Target Amount'\]

\- actual_amount: column_values\['Actual Amount'\]

\- start_date: column_values\['Start Date'\]

\- end_date: column_values\['End Date'\]

\- status: column_values\['Status'\]

\- store_location: column_values\['Store Location'\]

\- customer_target: column_values\['Customer Target'\]

\- notes: column_values\['Notes'\]

\- last_updated: item.updated_at

**Sync Logic:**

- Run daily at 2 AM NZT (cron: 0 0 2 \* \* \*)
- Fetch all items from stock clearance board
- Transform to stock clearance event format
- Upsert into stock_clearance_events table (match on monday_item_id)
- Calculate total actual clearance amount
- Update Demand Planning KR2.1 progress: (total_actual / \$2,000,000) × 100
- Detect conflicts: flag events with overlapping dates in same department

**Environment Variables:**

- MONDAY_API_TOKEN - Personal API token
- MONDAY_STOCK_CLEARANCE_BOARD_ID - Board ID from URL

## Database Schema

### Tables

\-- Company OKRs

CREATE TABLE company_okr (

id INTEGER PRIMARY KEY AUTOINCREMENT,

title TEXT NOT NULL,

description TEXT,

owner_name TEXT,

target_completion_date TEXT,

progress INTEGER DEFAULT 0,

status TEXT DEFAULT 'not_started',

fiscal_year TEXT,

created_at INTEGER DEFAULT (unixepoch() \* 1000),

updated_at INTEGER DEFAULT (unixepoch() \* 1000)

);

\-- Department OKRs

CREATE TABLE department_okr (

id INTEGER PRIMARY KEY AUTOINCREMENT,

company_okr_id INTEGER,

title TEXT NOT NULL,

description TEXT,

department_name TEXT NOT NULL,

owner_name TEXT,

target_completion_date TEXT,

progress INTEGER DEFAULT 0,

status TEXT DEFAULT 'not_started',

created_at INTEGER DEFAULT (unixepoch() \* 1000),

updated_at INTEGER DEFAULT (unixepoch() \* 1000),

FOREIGN KEY (company_okr_id) REFERENCES company_okr(id)

);

\-- Key Results

CREATE TABLE key_result (

id INTEGER PRIMARY KEY AUTOINCREMENT,

department_okr_id INTEGER,

title TEXT NOT NULL,

description TEXT,

target_value REAL,

current_value REAL DEFAULT 0,

unit TEXT,

progress INTEGER DEFAULT 0,

status TEXT DEFAULT 'not_started',

owner_name TEXT,

created_at INTEGER DEFAULT (unixepoch() \* 1000),

updated_at INTEGER DEFAULT (unixepoch() \* 1000),

FOREIGN KEY (department_okr_id) REFERENCES department_okr(id)

);

\-- Initiatives

CREATE TABLE initiative (

id INTEGER PRIMARY KEY AUTOINCREMENT,

key_result_id INTEGER,

title TEXT NOT NULL,

description TEXT,

owner_name TEXT,

start_date TEXT,

end_date TEXT,

progress INTEGER DEFAULT 0,

status TEXT DEFAULT 'not_started',

budget REAL,

actual_spend REAL DEFAULT 0,

created_at INTEGER DEFAULT (unixepoch() \* 1000),

updated_at INTEGER DEFAULT (unixepoch() \* 1000),

FOREIGN KEY (key_result_id) REFERENCES key_result(id)

);

\-- Status Change Audit Log

CREATE TABLE status_change_log (

id INTEGER PRIMARY KEY AUTOINCREMENT,

entity_type TEXT NOT NULL,

entity_id INTEGER NOT NULL,

entity_title TEXT,

old_status TEXT,

new_status TEXT,

changed_by_id TEXT NOT NULL,

changed_by_name TEXT,

changed_by_email TEXT,

changed_at INTEGER DEFAULT (unixepoch() \* 1000),

notes TEXT

);

\-- Margin Data (from Cin7)

CREATE TABLE margin_data (

id INTEGER PRIMARY KEY AUTOINCREMENT,

customer_id TEXT,

customer_name TEXT,

product_id TEXT,

product_name TEXT,

revenue REAL NOT NULL,

cogs REAL NOT NULL,

gross_margin REAL NOT NULL,

margin_percentage REAL NOT NULL,

transaction_date INTEGER NOT NULL,

fiscal_month TEXT NOT NULL,

department_name TEXT,

notes TEXT,

created_at INTEGER DEFAULT (unixepoch() \* 1000)

);

\-- Financial Metrics (for OKR auto-update)

CREATE TABLE financial_metrics (

id INTEGER PRIMARY KEY AUTOINCREMENT,

metric_name TEXT NOT NULL UNIQUE,

current_value REAL NOT NULL,

target_value REAL,

department_id INTEGER,

okr_id INTEGER,

okr_type TEXT,

last_updated INTEGER DEFAULT (unixepoch() \* 1000)

);

\-- Stock Clearance Events (from Monday.com)

CREATE TABLE stock_clearance_events (

id INTEGER PRIMARY KEY AUTOINCREMENT,

monday_item_id TEXT UNIQUE,

title TEXT NOT NULL,

department_name TEXT NOT NULL,

event_type TEXT NOT NULL,

target_amount REAL NOT NULL,

actual_amount REAL DEFAULT 0,

start_date TEXT,

end_date TEXT,

status TEXT DEFAULT 'planned',

store_location TEXT,

customer_target TEXT,

notes TEXT,

last_updated INTEGER DEFAULT (unixepoch() \* 1000),

created_at INTEGER DEFAULT (unixepoch() \* 1000)

);

\-- Escalation Tracking (email-based)

CREATE TABLE escalation_log (

id INTEGER PRIMARY KEY AUTOINCREMENT,

escalated_by TEXT NOT NULL,

escalated_to TEXT NOT NULL,

subject TEXT,

category TEXT,

resolution_pathway TEXT,

escalation_date INTEGER NOT NULL,

resolved_date INTEGER,

status TEXT DEFAULT 'open',

notes TEXT,

created_at INTEGER DEFAULT (unixepoch() \* 1000)

);

## Backend Procedures (tRPC)

### Company OKR Procedures

- companyOkr.getAll - Get all company OKRs with optional filtering
- companyOkr.getById - Get single company OKR with all child department OKRs
- companyOkr.create - Create new company OKR (admin only)
- companyOkr.update - Update company OKR fields (admin only)
- companyOkr.updateStatus - Update status with validation and audit logging
- companyOkr.delete - Soft delete company OKR (admin only)

### Department OKR Procedures

- departmentOkr.getAll - Get all department OKRs with filtering by department
- departmentOkr.getById - Get single department OKR with all child key results
- departmentOkr.getByDepartment - Get all OKRs for specific department
- departmentOkr.create - Create new department OKR
- departmentOkr.update - Update department OKR fields
- departmentOkr.updateStatus - Update status with validation and audit logging
- departmentOkr.bulkUpdateStatus - Bulk update status for multiple OKRs (admin only)
- departmentOkr.delete - Soft delete department OKR

### Key Result Procedures

- keyResult.getAll - Get all key results with filtering
- keyResult.getById - Get single key result with all initiatives
- keyResult.create - Create new key result
- keyResult.update - Update key result fields
- keyResult.updateProgress - Update current value and auto-calculate progress
- keyResult.updateStatus - Update status with validation and audit logging
- keyResult.bulkUpdateStatus - Bulk update status for multiple key results (admin only)
- keyResult.delete - Soft delete key result

### Initiative Procedures

- initiative.getAll - Get all initiatives with filtering
- initiative.getById - Get single initiative
- initiative.create - Create new initiative
- initiative.update - Update initiative fields
- initiative.updateProgress - Update progress percentage
- initiative.updateStatus - Update status with validation and audit logging
- initiative.bulkUpdateStatus - Bulk update status for multiple initiatives (admin only)
- initiative.delete - Soft delete initiative

### Audit Log Procedures

- auditLog.getStatusChangeLogs - Get all status change logs with filtering (date range, entity type, user, status, search query)
- auditLog.exportToCSV - Generate CSV export of filtered logs

### Margin Dashboard Procedures

- margin.getMarginData - Get margin data with filtering (customer, product, date range, department)
- margin.getBlendedMargin - Calculate current blended margin percentage
- margin.getMarginByCustomer - Get customer-level margin analysis
- margin.getMarginByProduct - Get product-level margin analysis
- margin.getMarginTrend - Get month-over-month margin trend
- margin.syncCin7Data - Manual trigger for Cin7 data sync (admin only)
- margin.importCSV - Import margin data from CSV file (fallback option)

### Stock Clearance Procedures

- stockClearance.getEvents - Get all clearance events with filtering (department, date range, status)
- stockClearance.getSummary - Get summary: total target, total actual, progress %, by department breakdown
- stockClearance.syncMondayData - Manual trigger for Monday.com data sync (admin only)
- stockClearance.detectConflicts - Find overlapping events in same department

### Escalation Tracker Procedures

- escalation.getEscalations - Get all escalations with filtering
- escalation.getEscalationTrend - Monthly escalation count trend
- escalation.getProgressToTarget - Calculate progress toward 90% reduction

### System Procedures

- system.notifyOwner - Send notification to project owner (used for weekly reports and bulk update alerts)

## Frontend Pages

### 1\. Home Page (/)

- **Purpose:** Dashboard overview with key metrics
- **Content:**
  - Total OKRs count (company, department, key results, initiatives)
  - Status distribution (pie chart: on track, at risk, behind, completed)
  - Recent status changes (last 10)
  - Quick links to: KPI Cascade, Departments, Audit Log, Margin Dashboard, Stock Clearance
- **Access:** All users

### 2\. KPI Cascade (/kpi-cascade)

- **Purpose:** Hierarchical view of entire OKR structure
- **Layout:**
  - Expandable tree: Company OKR → Department OKRs → Key Results → Initiatives
  - Progress bars for each item
  - Status indicators (color-coded badges)
  - Owner names
- **Features:**
  - Filter by department, status, fiscal year
  - Bulk update for Department OKRs (admin only)
  - Checkbox selection
  - Status dropdown + Apply button
- **Access:** All users (bulk update: admin only)

### 3\. Department Detail (/department/:departmentName)

- **Purpose:** Detailed view of single department's OKRs
- **Content:**
  - Department name and description
  - All OKRs for this department
  - All Key Results grouped by OKR
  - All Initiatives grouped by Key Result
  - Progress charts
- **Features:**
  - Bulk update for all entity types (OKRs, KRs, Initiatives)
  - Separate bulk update controls for each entity type
  - Checkbox selection per table
  - Status dropdown + Apply button per section
- **Access:** All users (bulk update: admin only)

### 4\. Status Audit Log (/audit-log)

- **Purpose:** Complete audit trail of status changes
- **Layout:**
  - Filter panel (top):
    - Search input (full-text search)
    - Date range (start date, end date)
    - Entity type dropdown
    - User dropdown (populated from logs)
    - Old/New status dropdowns
    - Clear Filters button
  - Results table:
    - Columns: Timestamp, Entity Type, Entity Title, Old Status → New Status, Changed By, Notes
    - Sortable by timestamp (default: newest first)
  - Export button: "Export to CSV ({count} items)"
- **Features:**
  - Real-time filtering (client-side using useMemo)
  - CSV export with filtered results
  - Shows active filter count in export button
- **Access:** Admin only

### 5\. Live Margin Dashboard (/margin-dashboard)

- **Purpose:** Track gross margin improvement (52% → 60%)
- **Layout:**
  - Header metrics:
    - Current Blended Margin: 54.2%
    - Target: 60%
    - Progress: 27.5% (2.2 of 8 percentage points achieved)
  - Charts:
    - Month-over-month trend line chart
    - Customer-level margin bar chart (top 20 customers)
    - Product-level margin bar chart (top 20 products)
    - Department breakdown pie chart
  - Data table:
    - Recent transactions with revenue, COGS, margin %
    - Sortable and filterable
- **Features:**
  - Date range filter
  - Department filter
  - Manual sync button (admin only)
  - CSV import button (admin only)
  - Last sync timestamp display
- **Access:** All users (sync/import: admin only)

### 6\. Stock Clearance Calendar (/stock-clearance)

- **Purpose:** Track \$2M stock clearance target
- **Layout:**
  - Header metrics:
    - Total Target: \$2,000,000
    - Total Actual: \$1,245,000
    - Progress: 62.3%
  - Department breakdown:
    - Sales B2B: \$850K / \$1M (85%)
    - Retail: \$280K / \$700K (40%)
    - Demand Planning: \$115K / \$300K (38%)
  - Calendar view:
    - Monthly calendar with events
    - Color-coded by department
    - Click event to see details
  - Events table:
    - Columns: Event Title, Department, Type, Target, Actual, Progress %, Start Date, End Date, Status
    - Sortable and filterable
- **Features:**
  - Filter by department, status, date range
  - Manual sync button (admin only)
  - Conflict detection warnings
  - Last sync timestamp display
- **Access:** All users (sync: admin only)

## UI/UX Design Guidelines

### Color Scheme

- **Primary:** Blue (#3B82F6) - for primary actions, links
- **Success:** Green (#10B981) - for "on track" and "completed" status
- **Warning:** Orange (#F59E0B) - for "at risk" status
- **Danger:** Red (#EF4444) - for "behind" status
- **Neutral:** Gray (#6B7280) - for "not started" and disabled states

### Status Indicators

- **on_track:** Green badge with checkmark icon
- **at_risk:** Orange badge with warning icon
- **behind:** Red badge with alert icon
- **completed:** Green badge with checkmark (filled)
- **not_started:** Gray badge with circle icon

### Progress Bars

- 0-69%: Red background
- 70-89%: Orange background
- 90-100%: Green background
- Show percentage text inside bar

### Typography

- **Headings:** Inter font, bold
- **Body:** Inter font, regular
- **Monospace:** (for IDs, codes) Fira Code

### Layout

- **Navigation:** Sidebar on left with logo, menu items, user profile at bottom
- **Content:** Main content area with breadcrumbs, page title, filters, and content
- **Responsive:** Mobile-first design, collapse sidebar on mobile

## Automation & Scheduling

### Daily Sync Jobs (2 AM NZT)

**Cin7 Margin Data Sync:**

// Cron: 0 0 2 \* \* \* (2 AM daily)

async function syncCin7MarginData() {

const cin7 = getCin7Client();

const yesterday = new Date();

yesterday.setDate(yesterday.getDate() - 1);

const sales = await cin7.getSalesInDateRange(yesterday, new Date());

for (const sale of sales) {

const marginRecords = cin7.transformToMarginData(sale);

await db.insertMarginData(marginRecords);

}

// Recalculate blended margin

const blendedMargin = await db.calculateBlendedMargin();

// Update Finance OKR 2.1 progress

const baseline = 52; // Starting margin

const target = 60; // Target margin

const progress = ((blendedMargin - baseline) / (target - baseline)) \* 100;

await db.updateFinancialMetric({

metric_name: 'blended_gross_margin',

current_value: blendedMargin,

target_value: target,

okr_type: 'key_result',

okr_id: FINANCE_OKR_2_1_ID, // Finance OKR 2.1

});

await db.updateKeyResultProgress(FINANCE_OKR_2_1_ID, progress);

}

**Monday.com Stock Clearance Sync:**

// Cron: 0 0 2 \* \* \* (2 AM daily)

async function syncMondayStockClearance() {

const monday = getMondayStockClearanceClient();

const items = await monday.getStockClearanceItems();

const events = monday.transformToStockClearanceEvents(items);

for (const event of events) {

await db.upsertStockClearanceEvent(event);

}

// Calculate total actual clearance

const summary = await monday.getStockClearanceSummary();

const target = 2000000; // \$2M

const progress = (summary.totalActual / target) \* 100;

// Update Demand Planning KR2.1 progress

await db.updateKeyResultProgress(DEMAND_PLANNING_KR_2_1_ID, progress);

}

### Weekly Status Report (Monday 9 AM NZT)

// Cron: 0 0 9 \* \* 1 (9 AM every Monday)

async function sendWeeklyStatusReport() {

const lastWeek = new Date();

lastWeek.setDate(lastWeek.getDate() - 7);

// Get status changes from last week

const statusChanges = await db.getStatusChangeLogs({

startDate: lastWeek,

endDate: new Date(),

});

// Get at-risk items

const atRiskItems = await db.getAllOKRs({

status: \['at_risk', 'behind'\],

});

// Get completed items

const completedItems = await db.getStatusChangeLogs({

startDate: lastWeek,

endDate: new Date(),

newStatus: 'completed',

});

// Calculate completion trends

const allOKRs = await db.getAllOKRs();

const onTrackCount = allOKRs.filter(o => o.status === 'on_track').length;

const onTrackPercentage = (onTrackCount / allOKRs.length) \* 100;

// Generate email content

const emailContent = \`

&lt;h2&gt;Weekly OKR Status Report&lt;/h2&gt;

&lt;h3&gt;Summary&lt;/h3&gt;

&lt;ul&gt;

&lt;li&gt;Status Changes: \${statusChanges.length}&lt;/li&gt;

&lt;li&gt;At-Risk Items: \${atRiskItems.length}&lt;/li&gt;

&lt;li&gt;Completed This Week: \${completedItems.length}&lt;/li&gt;

&lt;li&gt;On Track: \${onTrackPercentage.toFixed(1)}%&lt;/li&gt;

&lt;/ul&gt;

&lt;h3&gt;At-Risk Items Requiring Attention&lt;/h3&gt;

&lt;table&gt;

\${atRiskItems.map(item => \`

&lt;tr&gt;

&lt;td&gt;\${item.type}&lt;/td&gt;

&lt;td&gt;\${item.title}&lt;/td&gt;

&lt;td&gt;\${item.status}&lt;/td&gt;

&lt;td&gt;\${item.progress}%&lt;/td&gt;

&lt;/tr&gt;

\`).join('')}

&lt;/table&gt;

&lt;h3&gt;Recently Completed&lt;/h3&gt;

&lt;ul&gt;

\${completedItems.map(item => \`

&lt;li&gt;\${item.entity_title} (\${item.entity_type})&lt;/li&gt;

\`).join('')}

&lt;/ul&gt;

\`;

await notifyOwner({

title: 'Weekly OKR Status Report',

content: emailContent,

});

}

## Error Handling

### Validation Errors

- **Status validation:** Return clear error message: "Cannot set status to 'behind' when progress is 0%. Use 'not_started' instead."
- **Required fields:** Highlight missing fields in red with error message below
- **Number ranges:** Validate target/current values are non-negative

### API Errors

- **Cin7 connection failure:** Log error, send notification to admin, skip sync, retry next scheduled run
- **Monday.com connection failure:** Same as Cin7
- **Rate limits:** Implement exponential backoff, respect API rate limits (Cin7: 60/min, Monday: varies by plan)

### User Errors

- **Unauthorized access:** Redirect to login or show "Access Denied" message
- **Insufficient permissions:** Show toast: "You don't have permission to perform this action. Contact an administrator."
- **Network errors:** Show retry button with error message

## Testing Requirements

### Unit Tests

- Test status validation logic (cannot set behind/at_risk at 0%)
- Test progress calculation ((current / target) × 100)
- Test bulk update validation
- Test data transformation (Cin7 → margin data, Monday → clearance events)

### Integration Tests

- Test Cin7 API connection and data sync
- Test Monday.com API connection and data sync
- Test OKR auto-update when margin/clearance data changes
- Test audit logging on status changes

### E2E Tests

- Test bulk update workflow (select items → update status → verify audit log)
- Test filter and export workflow on audit log page
- Test margin dashboard displays correct data after Cin7 sync
- Test stock clearance calendar displays correct data after Monday sync

## Deployment Configuration

### Environment Variables

\# Database

DATABASE_URL=&lt;mysql_connection_string&gt;

\# Authentication (Manus OAuth - auto-injected)

JWT_SECRET=&lt;auto_injected&gt;

OAUTH_SERVER_URL=&lt;auto_injected&gt;

VITE_OAUTH_PORTAL_URL=&lt;auto_injected&gt;

\# Cin7 Integration

CIN7_ACCOUNT_ID=&lt;user_provided&gt;

CIN7_API_KEY=&lt;user_provided&gt;

\# Monday.com Integration

MONDAY_API_TOKEN=&lt;user_provided&gt;

MONDAY_STOCK_CLEARANCE_BOARD_ID=&lt;user_provided&gt;

\# Notification (Manus - auto-injected)

BUILT_IN_FORGE_API_URL=&lt;auto_injected&gt;

BUILT_IN_FORGE_API_KEY=&lt;auto_injected&gt;

\# Escalation Email (future)

ESCALATION_EMAIL_ADDRESS=<escalations@sassports.co.nz>

### Cron Jobs

- Cin7 sync: 0 0 2 \* \* \* (2 AM NZT daily)
- Monday.com sync: 0 0 2 \* \* \* (2 AM NZT daily)
- Weekly report: 0 0 9 \* \* 1 (9 AM NZT Monday)

## Success Criteria

- ✅ All OKRs, Key Results, and Initiatives are tracked with progress and status
- ✅ Status changes are validated and logged to audit trail
- ✅ Bulk update works for all entity types with admin-only access
- ✅ Audit log is filterable, searchable, and exportable to CSV
- ✅ Cin7 integration syncs daily and updates Finance OKR 2.1 automatically
- ✅ Monday.com integration syncs daily and updates Demand Planning KR2.1 automatically
- ✅ Live Margin Dashboard shows real-time margin data with customer/product breakdown
- ✅ Stock Clearance Calendar shows progress toward \$2M target with department breakdown
- ✅ Weekly status reports are sent every Monday at 9 AM NZT
- ✅ System is responsive, accessible, and performs well with 100+ OKRs

## Future Enhancements

- **Mobile app** - Native iOS/Android app for on-the-go updates
- **Slack/Teams integration** - Post weekly reports to team channels
- **Advanced analytics** - Predictive analytics for OKR achievement likelihood
- **Escalation email parser** - Automatic parsing of escalation emails (currently manual)
- **Custom dashboards** - Allow users to create custom dashboard views
- **Whitelist management** - Currently implemented but not documented in this prompt

## Technical Stack

- **Frontend:** React 19, Tailwind CSS 4, shadcn/ui components, Wouter (routing)
- **Backend:** Node.js, Express 4, tRPC 11 (type-safe API)
- **Database:** MySQL/TiDB (via Drizzle ORM)
- **Authentication:** Manus OAuth (built-in)
- **Scheduling:** node-cron
- **APIs:** Cin7 Core REST API, Monday.com GraphQL API
- **Deployment:** Manus hosting platform

## Implementation Notes

- Start with core OKR data model and CRUD operations
- Add status validation and audit logging
- Build KPI Cascade and Department Detail pages
- Implement bulk update feature
- Add Audit Log page with filters and export
- Integrate Cin7 API for margin tracking
- Integrate Monday.com API for stock clearance
- Build Live Margin Dashboard and Stock Clearance Calendar
- Set up automated sync jobs and weekly reports
- Test all features and deploy

**This prompt contains all business logic, data models, API integrations, and UI specifications needed to rebuild the SAS Sports OKR Dashboard system from scratch.**