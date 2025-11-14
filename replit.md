# Qawwali Night - Ticket Admin Panel

## Overview
A Flask-based web application for managing ticket sales and check-ins for a Qawwali Night event. The system provides secure admin access to search tickets, view details, and mark attendees as checked in.

## Recent Changes
- **October 25, 2025**: Successfully migrated project to Replit environment
  - Migrated from Replit Agent to standard Replit environment
  - Installed all dependencies using uv package manager
  - Configured Gunicorn workflow for production-ready deployment
  - Set up admin credentials as secure environment variables
  - Verified application is running successfully on port 5000
  - Database tables automatically initialized on startup
  
- **October 6, 2025**: Initial implementation of the Ticket Admin Panel
  - Set up Flask application with Supabase database integration
  - Created admin login system with secure session management
  - Implemented ticket search dashboard
  - Added check-in functionality for marking tickets as used
  - Built all tickets view with add ticket functionality
  - Applied Bootstrap 5 responsive design with color-coded payment statuses

## Features
- **Admin Login**: Secure authentication for administrative access
- **Ticket Search**: Search tickets by serial number with complete details display
- **Check-in Management**: Mark tickets as used/checked-in at entry time
- **Ticket Management**: View all tickets in a table, add new tickets manually
- **Responsive Design**: Mobile-friendly interface using Bootstrap 5
- **Color-Coded Status**: Green for Paid tickets, Red for Pending
- **Visual Indicators**: Check-in badge for used tickets

## Project Architecture

### Backend (Flask)
- `app.py`: Main Flask application with routes and database logic
- Database: Supabase PostgreSQL with `tickets` table

### Frontend
- `templates/base.html`: Base template with navigation and Bootstrap setup
- `templates/login.html`: Admin login page
- `templates/dashboard.html`: Ticket search and check-in dashboard
- `templates/all_tickets.html`: All tickets listing and add ticket form
- `static/css/style.css`: Custom CSS for payment status colors and styling

### Database Schema (tickets table)
- `id`: UUID primary key
- `serial_number`: Unique ticket serial number
- `buyer_name`: Name of the ticket buyer
- `contact_number`: Buyer's contact information
- `ticket_type`: VIP or Regular
- `payment_status`: Paid or Pending
- `purchase_date`: Timestamp (auto-generated)
- `checked_in`: Boolean (default false)

## Environment Variables
Required environment variables (all must be set):
- `DATABASE_URL`: Supabase PostgreSQL connection string
- `SESSION_SECRET`: Flask session secret key (must be a strong random value)
- `ADMIN_USERNAME`: Admin login username
- `ADMIN_PASSWORD`: Admin login password

## Security Features
- All credentials stored as environment variables (not hardcoded)
- Password hashing using Werkzeug's security functions
- Secure password comparison with `check_password_hash`
- Session secrets enforced (no insecure fallbacks)
- Debug mode disabled for production use
- Secure session management with Flask-Session
- No plaintext password storage or comparison

## Tech Stack
- Flask 3.1.2
- SQLAlchemy 2.0.43
- Flask-Session 0.8.0
- Bootstrap 5.3.0
- Supabase (PostgreSQL)
