"""
Django management command to seed initial data for the sasokr OKR project.

This command creates sample data for:
- Fiscal Years (2025, 2026)
- Cycles (Q1-Q4 for each fiscal year)
- Departments (Sales, Production, Finance, etc.)
- Company OKRs with realistic sports equipment company examples
- Department OKRs linked to Company OKRs
- Key Results for Department OKRs
- Initiatives for Key Results

Usage:
    python manage.py seed_data
"""

from datetime import date
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.utils import timezone
from okr_dashboard.models import (
    FiscalYear,
    Cycle,
    Department,
    CompanyOKR,
    DepartmentOKR,
    KeyResult,
    Initiative,
    User,
)


class Command(BaseCommand):
    help = 'Seeds initial data for the sasokr OKR project'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting data seeding...'))

        # Create or get admin user for ownership
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@sassports.com',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user'))

        # Step 1: Create Fiscal Years
        fiscal_years = self.create_fiscal_years()

        # Step 2: Create Cycles
        cycles = self.create_cycles(fiscal_years)

        # Step 3: Create Departments
        departments = self.create_departments(admin_user)

        # Step 4: Create Company OKRs
        active_cycle = cycles['Q1_2026']
        company_okrs = self.create_company_okrs(active_cycle, admin_user)

        # Step 5: Create Department OKRs
        dept_okrs = self.create_department_okrs(
            company_okrs, departments, admin_user
        )

        # Step 6: Create Key Results
        key_results = self.create_key_results(dept_okrs, admin_user)

        # Step 7: Create Initiatives
        self.create_initiatives(key_results, admin_user)

        self.stdout.write(
            self.style.SUCCESS('Data seeding completed successfully!')
        )

    def create_fiscal_years(self):
        """Create FiscalYears for 2025 and 2026."""
        fiscal_years = {}

        for year in [2025, 2026]:
            fy, created = FiscalYear.objects.get_or_create(
                year=year,
                defaults={
                    'start_date': date(year, 1, 1),
                    'end_date': date(year, 12, 31),
                }
            )
            fiscal_years[year] = fy
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: FY{year}')

        return fiscal_years

    def create_cycles(self, fiscal_years):
        """Create Cycles (Q1-Q4) for each fiscal year."""
        cycles = {}
        quarters = [
            ('Q1', 1, 1, 3, 31),
            ('Q2', 4, 1, 6, 30),
            ('Q3', 7, 1, 9, 30),
            ('Q4', 10, 1, 12, 31),
        ]

        for year, fy in fiscal_years.items():
            for q_name, start_month, start_day, end_month, end_day in quarters:
                # Q1 2026 should be active
                is_active = (year == 2026 and q_name == 'Q1')
                cycle_name = f'{q_name} {year}'

                cycle, created = Cycle.objects.get_or_create(
                    name=cycle_name,
                    fiscal_year=fy,
                    defaults={
                        'start_date': date(year, start_month, start_day),
                        'end_date': date(year, end_month, end_day),
                        'is_active': is_active,
                    }
                )

                # Update is_active if the cycle already exists
                if not created and cycle.is_active != is_active:
                    cycle.is_active = is_active
                    cycle.save()

                cycles[f'{q_name}_{year}'] = cycle
                status = 'Created' if created else 'Already exists'
                active_str = ' (ACTIVE)' if is_active else ''
                self.stdout.write(f'  {status}: {cycle_name}{active_str}')

        return cycles

    def create_departments(self, admin_user):
        """Create Departments."""
        dept_names = [
            ('Sales', 'Responsible for revenue generation and customer relationships'),
            ('Production', 'Manufacturing and product quality assurance'),
            ('Finance', 'Financial planning, budgeting, and reporting'),
            ('Demand Planning', 'Inventory management and demand forecasting'),
            ('Front End', 'Customer-facing digital platforms and e-commerce'),
            ('IT', 'Technology infrastructure and systems support'),
            ('Retail', 'Physical store operations and retail strategy'),
            ('SAS Creative', 'Brand design, marketing content, and creative campaigns'),
        ]

        departments = {}
        for name, description in dept_names:
            dept, created = Department.objects.get_or_create(
                name=name,
                defaults={
                    'description': description,
                    'lead': admin_user,
                }
            )
            departments[name] = dept
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: {name}')

        return departments

    def create_company_okrs(self, active_cycle, admin_user):
        """Create sample Company OKRs for the active cycle."""
        company_okr_data = [
            {
                'title': 'Achieve $50M Revenue with 15% Growth',
                'description': (
                    'Drive sustainable revenue growth through market expansion, '
                    'product innovation, and customer acquisition.'
                ),
                'progress': Decimal('35.00'),
                'status': 'on_track',
            },
            {
                'title': 'Launch 3 New Product Lines Successfully',
                'description': (
                    'Innovate and launch new product lines targeting emerging sports '
                    'segments to diversify revenue streams.'
                ),
                'progress': Decimal('25.00'),
                'status': 'on_track',
            },
            {
                'title': 'Improve Customer Satisfaction to 90% NPS',
                'description': (
                    'Enhance customer experience across all touchpoints to achieve '
                    'industry-leading Net Promoter Score.'
                ),
                'progress': Decimal('42.00'),
                'status': 'on_track',
            },
        ]

        company_okrs = []
        for data in company_okr_data:
            okr, created = CompanyOKR.objects.get_or_create(
                cycle=active_cycle,
                title=data['title'],
                defaults={
                    'description': data['description'],
                    'owner': admin_user,
                    'target_completion_date': active_cycle.end_date,
                    'progress': data['progress'],
                    'status': data['status'],
                }
            )
            company_okrs.append(okr)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'  {status}: Company OKR - {data["title"]}')

        return company_okrs

    def create_department_okrs(self, company_okrs, departments, admin_user):
        """Create sample Department OKRs linked to Company OKRs."""
        dept_okr_data = [
            # Linked to Revenue Growth Company OKR
            {
                'company_okr': company_okrs[0],
                'department': departments['Sales'],
                'title': 'Increase Sales by 20% Year-Over-Year',
                'description': 'Expand customer base and increase average order value',
                'progress': Decimal('45.00'),
                'status': 'on_track',
            },
            {
                'company_okr': company_okrs[0],
                'department': departments['Retail'],
                'title': 'Open 5 New Retail Locations',
                'description': 'Expand physical retail presence in key markets',
                'progress': Decimal('40.00'),
                'status': 'on_track',
            },
            {
                'company_okr': company_okrs[0],
                'department': departments['Front End'],
                'title': 'Increase E-commerce Revenue by 25%',
                'description': 'Optimize online store and digital marketing campaigns',
                'progress': Decimal('30.00'),
                'status': 'on_track',
            },
            # Linked to New Product Lines Company OKR
            {
                'company_okr': company_okrs[1],
                'department': departments['Production'],
                'title': 'Launch 3 New Product Lines on Schedule',
                'description': 'Deliver high-quality new products meeting market demands',
                'progress': Decimal('33.00'),
                'status': 'on_track',
            },
            {
                'company_okr': company_okrs[1],
                'department': departments['SAS Creative'],
                'title': 'Create Marketing Campaigns for New Products',
                'description': 'Develop compelling brand stories and marketing materials',
                'progress': Decimal('25.00'),
                'status': 'on_track',
            },
            # Linked to Customer Satisfaction Company OKR
            {
                'company_okr': company_okrs[2],
                'department': departments['Front End'],
                'title': 'Achieve 4.5+ Star App Rating',
                'description': 'Improve mobile app user experience and performance',
                'progress': Decimal('50.00'),
                'status': 'on_track',
            },
            {
                'company_okr': company_okrs[2],
                'department': departments['IT'],
                'title': 'Reduce System Downtime by 50%',
                'description': 'Improve infrastructure reliability and monitoring',
                'progress': Decimal('60.00'),
                'status': 'on_track',
            },
        ]

        dept_okrs = []
        for data in dept_okr_data:
            okr, created = DepartmentOKR.objects.get_or_create(
                company_okr=data['company_okr'],
                department=data['department'],
                title=data['title'],
                defaults={
                    'description': data['description'],
                    'owner': admin_user,
                    'target_date': data['company_okr'].cycle.end_date,
                    'progress': data['progress'],
                    'status': data['status'],
                }
            )
            dept_okrs.append(okr)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(
                f'  {status}: Dept OKR - {data["department"].name}: {data["title"]}'
            )

        return dept_okrs

    def create_key_results(self, dept_okrs, admin_user):
        """Create sample Key Results for Department OKRs."""
        key_result_data = [
            # Sales Department Key Results
            {
                'dept_okr': dept_okrs[0],
                'title': 'Acquire 500 New B2B Customers',
                'type': 'numeric',
                'target_value': Decimal('500'),
                'current_value': Decimal('225'),
                'unit': 'customers',
            },
            {
                'dept_okr': dept_okrs[0],
                'title': 'Increase Average Order Value to $750',
                'type': 'numeric',
                'target_value': Decimal('750'),
                'current_value': Decimal('650'),
                'unit': '$',
            },
            # Retail Department Key Results
            {
                'dept_okr': dept_okrs[1],
                'title': 'Complete 5 Store Openings',
                'type': 'numeric',
                'target_value': Decimal('5'),
                'current_value': Decimal('2'),
                'unit': 'stores',
            },
            {
                'dept_okr': dept_okrs[1],
                'title': 'Achieve $2M Revenue per New Store',
                'type': 'numeric',
                'target_value': Decimal('2000000'),
                'current_value': Decimal('1500000'),
                'unit': '$',
            },
            # Front End E-commerce Key Results
            {
                'dept_okr': dept_okrs[2],
                'title': 'Increase Website Conversion Rate to 3.5%',
                'type': 'percentage',
                'target_value': Decimal('3.5'),
                'current_value': Decimal('2.8'),
                'unit': '%',
            },
            {
                'dept_okr': dept_okrs[2],
                'title': 'Reduce Cart Abandonment to 65%',
                'type': 'percentage',
                'target_value': Decimal('65'),
                'current_value': Decimal('72'),
                'unit': '%',
            },
            # Production Key Results
            {
                'dept_okr': dept_okrs[3],
                'title': 'Launch Trail Running Shoe Line by March',
                'type': 'boolean',
                'target_value': Decimal('1'),
                'current_value': Decimal('0.4'),
                'unit': 'milestone',
            },
            {
                'dept_okr': dept_okrs[3],
                'title': 'Launch Smart Fitness Tracker by June',
                'type': 'boolean',
                'target_value': Decimal('1'),
                'current_value': Decimal('0.3'),
                'unit': 'milestone',
            },
            # SAS Creative Key Results
            {
                'dept_okr': dept_okrs[4],
                'title': 'Create 15 Product Launch Videos',
                'type': 'numeric',
                'target_value': Decimal('15'),
                'current_value': Decimal('5'),
                'unit': 'videos',
            },
            {
                'dept_okr': dept_okrs[4],
                'title': 'Achieve 10M Social Media Impressions',
                'type': 'numeric',
                'target_value': Decimal('10000000'),
                'current_value': Decimal('2500000'),
                'unit': 'impressions',
            },
            # Front End App Rating Key Results
            {
                'dept_okr': dept_okrs[5],
                'title': 'Reduce App Load Time to 2 Seconds',
                'type': 'numeric',
                'target_value': Decimal('2'),
                'current_value': Decimal('3.2'),
                'unit': 'seconds',
            },
            {
                'dept_okr': dept_okrs[5],
                'title': 'Resolve 95% of User-Reported Bugs',
                'type': 'percentage',
                'target_value': Decimal('95'),
                'current_value': Decimal('78'),
                'unit': '%',
            },
            # IT Downtime Key Results
            {
                'dept_okr': dept_okrs[6],
                'title': 'Achieve 99.9% System Uptime',
                'type': 'percentage',
                'target_value': Decimal('99.9'),
                'current_value': Decimal('99.4'),
                'unit': '%',
            },
            {
                'dept_okr': dept_okrs[6],
                'title': 'Implement Automated Monitoring for 50 Services',
                'type': 'numeric',
                'target_value': Decimal('50'),
                'current_value': Decimal('35'),
                'unit': 'services',
            },
        ]

        key_results = []
        for data in key_result_data:
            kr, created = KeyResult.objects.get_or_create(
                department_okr=data['dept_okr'],
                title=data['title'],
                defaults={
                    'description': f'Measurable outcome for {data["dept_okr"].title}',
                    'owner': admin_user,
                    'type': data['type'],
                    'target_value': data['target_value'],
                    'current_value': data['current_value'],
                    'unit': data['unit'],
                }
            )

            # Calculate progress if newly created
            if created:
                kr.update_progress()

            key_results.append(kr)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(
                f'  {status}: Key Result - {data["title"]}'
            )

        return key_results

    def create_initiatives(self, key_results, admin_user):
        """Create sample Initiatives for Key Results."""
        initiative_data = [
            # Initiatives for Sales Key Results
            {
                'key_result': key_results[0],
                'title': 'Launch B2B Sales Campaign',
                'description': 'Targeted outreach to sports equipment retailers',
                'status': 'in_progress',
                'budget': Decimal('50000'),
                'actual_spend': Decimal('25000'),
            },
            {
                'key_result': key_results[0],
                'title': 'Attend 3 Industry Trade Shows',
                'description': 'Showcase products at major sports trade events',
                'status': 'in_progress',
                'budget': Decimal('75000'),
                'actual_spend': Decimal('30000'),
            },
            {
                'key_result': key_results[1],
                'title': 'Implement Upsell Recommendation Engine',
                'description': 'AI-powered product recommendations to increase AOV',
                'status': 'in_progress',
                'budget': Decimal('30000'),
                'actual_spend': Decimal('15000'),
            },
            # Initiatives for Retail Key Results
            {
                'key_result': key_results[2],
                'title': 'Secure Leases for 5 Store Locations',
                'description': 'Negotiate and finalize retail space agreements',
                'status': 'in_progress',
                'budget': Decimal('500000'),
                'actual_spend': Decimal('200000'),
            },
            {
                'key_result': key_results[2],
                'title': 'Hire and Train Store Staff',
                'description': 'Recruit 25 employees for new store locations',
                'status': 'todo',
                'budget': Decimal('150000'),
                'actual_spend': Decimal('0'),
            },
            # Initiatives for E-commerce Key Results
            {
                'key_result': key_results[4],
                'title': 'A/B Test Checkout Flow Improvements',
                'description': 'Optimize checkout process to increase conversions',
                'status': 'in_progress',
                'budget': Decimal('20000'),
                'actual_spend': Decimal('12000'),
            },
            {
                'key_result': key_results[5],
                'title': 'Implement Cart Recovery Email Campaign',
                'description': 'Automated emails to recover abandoned carts',
                'status': 'done',
                'budget': Decimal('15000'),
                'actual_spend': Decimal('14000'),
            },
            # Initiatives for Production Key Results
            {
                'key_result': key_results[6],
                'title': 'Complete Trail Running Shoe Prototype',
                'description': 'Finalize design and manufacturing specifications',
                'status': 'in_progress',
                'budget': Decimal('100000'),
                'actual_spend': Decimal('60000'),
            },
            {
                'key_result': key_results[7],
                'title': 'Partner with Fitness Tech Company',
                'description': 'Strategic partnership for smart tracker technology',
                'status': 'in_progress',
                'budget': Decimal('200000'),
                'actual_spend': Decimal('50000'),
            },
            # Initiatives for Marketing Key Results
            {
                'key_result': key_results[8],
                'title': 'Produce Product Launch Video Series',
                'description': 'High-quality video content for new product lines',
                'status': 'in_progress',
                'budget': Decimal('80000'),
                'actual_spend': Decimal('30000'),
            },
            {
                'key_result': key_results[9],
                'title': 'Influencer Partnership Campaign',
                'description': 'Collaborate with 20 sports influencers',
                'status': 'in_progress',
                'budget': Decimal('100000'),
                'actual_spend': Decimal('40000'),
            },
            # Initiatives for App Performance Key Results
            {
                'key_result': key_results[10],
                'title': 'Optimize App Database Queries',
                'description': 'Reduce database response time by 40%',
                'status': 'in_progress',
                'budget': Decimal('25000'),
                'actual_spend': Decimal('15000'),
            },
            {
                'key_result': key_results[11],
                'title': 'Implement Bug Tracking Dashboard',
                'description': 'Real-time bug tracking and prioritization system',
                'status': 'done',
                'budget': Decimal('10000'),
                'actual_spend': Decimal('9500'),
            },
            # Initiatives for IT Uptime Key Results
            {
                'key_result': key_results[12],
                'title': 'Deploy Redundant Server Infrastructure',
                'description': 'Failover systems to prevent downtime',
                'status': 'in_progress',
                'budget': Decimal('150000'),
                'actual_spend': Decimal('90000'),
            },
            {
                'key_result': key_results[13],
                'title': 'Implement Automated Alerting System',
                'description': 'Real-time monitoring and alerting for all services',
                'status': 'in_progress',
                'budget': Decimal('40000'),
                'actual_spend': Decimal('25000'),
            },
        ]

        initiatives = []
        for data in initiative_data:
            initiative, created = Initiative.objects.get_or_create(
                key_result=data['key_result'],
                title=data['title'],
                defaults={
                    'description': data['description'],
                    'owner': admin_user,
                    'status': data['status'],
                    'start_date': data['key_result'].department_okr.company_okr.cycle.start_date,
                    'end_date': data['key_result'].department_okr.company_okr.cycle.end_date,
                    'budget': data['budget'],
                    'actual_spend': data['actual_spend'],
                }
            )
            initiatives.append(initiative)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(
                f'  {status}: Initiative - {data["title"]}'
            )

        return initiatives
