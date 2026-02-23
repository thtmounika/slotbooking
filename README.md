# SlotBooking

SlotBooking is a web-based appointment and slot booking system designed for sports facilities, event venues, and service providers. Built using Flask, MySQL, and Bootstrap, SlotBooker enables users to browse real-time availability and book hourly slots instantly, while providing admins with powerful tools to create and manage multiple slots efficiently.

With secure role-based authentication, an intuitive and mobile-friendly interface, and robust database integration, SlotBooking prevents double-booking, displays live booking status, and allows admins to see who booked each slot. Its clean design makes scheduling simple and transparent, whether for cricket turfs, football grounds, fitness arenas, or club activities.

SlotBooking is modular, scalable, and ready for further expansion—such as payment integration, notifications, or calendar sync—making it a practical solution for real-world appointment management.

## Features
- Role-based login for users and admins
- Users can browse and book hourly slots (shows real-time availability)
- Admins can add multiple slots at once, view bookings, and see who booked
- Easy MySQL database setup

## Tech Stack
- Flask, Python
- MySQL

## Setup
1. Clone repo:  
   `git clone https://github.com/your-username/slotbooking.git`
2. Install dependencies:  
   `pip install -r requirements.txt`
3. Configure your MySQL credentials in `config.py`
4. Run the SQL from README or `/docs/` to create the database and tables
5. Run the app:  
   `python app.py`
