# Vendor/OEM escalation-matrix contacts and NDC-DRS-BLR officer contacts,
# extracted from escalation_matrix.pdf (pages 8-21).
# NOTE: the PDF gives phone numbers (and sometimes email) for vendor/OEM
# contacts, but for the internal "Officers Contacts (NDC-DRS-BLR)" and
# "DCO Karnataka" sections it gives ONLY phone numbers — no official email
# addresses are listed anywhere in the source document for these officers.
# That's why incident-raise notification emails cannot yet be routed to the
# real RACI contacts' inboxes and are temporarily routed to a single demo
# address instead (see notifications/services.py DEMO_EMAIL_OVERRIDE).
#
# Each row: (category, level, name, designation, phone, email, notes)
ESCALATION_CONTACTS = [
    # --- Trellix ---
    ('Trellix', '', 'Nasim Ahmad', 'CSM', '', 'Nasim_Ahmad@trellix.com', ''),
    ('Trellix', '', 'Keith Leong', 'Sr Director Customer Success', '', 'keith.leong@trellix.com', 'Additional Management'),
    ('Trellix', '', 'Gaurav Pant', 'Sales', '+91-9560699948', 'gaurav.pant@trellix.com', ''),
    ('Trellix', '', 'Gourav Kumar', 'Sales', '+91-9582500167', 'gourav.kumar@trellix.com', ''),
    ('Trellix', '', 'Toll-Free', '', '000 800 050 2088', '', 'India toll-free'),

    # --- FortiNet ---
    ('FortiNet', 'Level 1', 'Vijay Damani', 'Major Account Manager-Govt', '9971402724', 'vdamani@fortinet.com', ''),
    ('FortiNet', 'Level 1', 'Rahul Maheshwari', 'Systems Engineer', '9602623112', 'rmaheshwari@fortinet.com', ''),
    ('FortiNet', 'Level 1', 'Ranbir Bhatia', 'Manager-Central & Defence', '9818883449', 'rsinghbhatia@fortinet.com', ''),
    ('FortiNet', 'Level 2', 'Rajeev Saxena', 'Sr Manager-North Public', '9999680068', 'saxenar@fortinet.com', ''),
    ('FortiNet', 'Level 2', 'Sameer Advani', 'Sr. SE Manager-Govt', '9871115000', 'sameeradvani@fortinet.com', ''),
    ('FortiNet', 'Level 3', 'Nitin Gupta', 'Director-Public Sector Sales', '9310362598', 'nitingupta@fortinet.com', ''),

    # --- F5 ---
    ('F5', 'Level 1', 'F5 Support Team', '', '000-800-650-0356', '', 'Toll-free (Bharti Airtel)'),
    ('F5', 'Level 1', 'F5 Support Team', '', '000-800-650-1448', '', 'Toll-free (other operators)'),
    ('F5', 'Level 2', 'F5 Support Duty Manager', '', '', '', ''),
    ('F5', 'Level 3', 'F5 Sales Account Manager', '', '', '', ''),

    # --- Railtel ---
    ('Railtel', '', 'Toll-Free', '', '1800117245 / 011-22900400', '', ''),
    ('Railtel', 'After 1hr', 'Mr. Ramu', 'L1 Support', '7349249761', 'ramu@railtelindia.com', ''),
    ('Railtel', 'After 4hrs', 'Mr. Krishna Chintada', '', '9701913364', 'krishna.chintada@railtelindia.com', ''),
    ('Railtel', 'After 6hrs', 'Mr. U.P. Raju', 'DGM/MPLS', '9849019407', '', ''),
    ('Railtel', 'After 8hrs', 'Shri A Siva Prasad', 'Jt. GM/NOC', '9849658107', '', ''),
    ('Railtel', '', 'Helpdesk', '', '', 'helpdesk@railtelindia.com', ''),
    ('Railtel', '', 'NOC', '', '', 'ibwnocsc@railtelindia.com', ''),

    # --- PGCIL ---
    ('PGCIL', '1st level intimation', 'Helpdesk', '', '011-40722100', 'powertel.helpdesk@powergrid.in', ''),
    ('PGCIL', '1st level intimation', 'NOC', '', '', 'ntocnoc@powergrid.in', ''),
    ('PGCIL', '1st level (after 1hr)', 'Anuj Kumar', '', '8825367667', 'anujk@powergrid.in', ''),
    ('PGCIL', '1st level (after 1hr)', 'Jatoth Naresh', '', '9652203553 / 8074257281', 'naresh2017@powergrid.in', ''),
    ('PGCIL', '1st level (alternate)', 'C Suresh', '', '8143891093', 'suresheb@powergrid.in', ''),
    ('PGCIL', '2nd level (after 2hrs)', 'Phani Bala Krishna Devaki', '', '8527768282', 'dphani@powergrid.in', ''),
    ('PGCIL', '3rd level (after 4hrs)', 'P Srinivas Rao', '', '9490459968', 'psrinivasarao01234@powergrid.in', ''),
    ('PGCIL', '3rd level (alternate)', 'Gandhi G', 'Sr. GM', '9448284845', 'gandhi@powergrid.in', ''),
    ('PGCIL', '4th level (after 6hrs, 9AM-8PM)', 'Ashish C. Gupta', 'CGM Country Head Operations', '9717347272', 'ashishgupta@powergrid.in', ''),

    # --- HPE ---
    ('HPE', 'Call Logging', 'Servers/Storages/Networking', '', '1800 4254 994 / 1800 425 8080', 'hpe.india@hpe.com', 'SLA 24x7&CTR or Standard/NBD'),
    ('HPE', 'Installation Support', '', '', '18004253999', 'installation.india@hpe.com', 'Standard Support Only'),
    ('HPE', 'GRS', 'TechCare', '', '1800 419 4994', '', '24/7 & CTR'),
    ('HPE', 'GRS', 'Complete Care', '', '1800 419 5234', '', ''),

    # --- HPI ---
    ('HPI', '', 'Jitender Kumar', 'Service Delivery Coordinator', '8769833833', 'j.singh1@hp.com', ''),
    ('HPI', '', 'Bineet Kumar Srivastava', 'Partner Account Manager', '9971988040', 'bineet.srivastava@hp.com', ''),
    ('HPI', '', 'Baban Kumar', 'Regional Manager', '9811395399', 'baban.kumar@hp.com', ''),
    ('HPI', '', 'Toll-Free', '', '1800-258-7270', '', ''),

    # --- Numeric / Novateur ---
    ('Numeric UPS', 'Level-1', 'Customer Excellence Centre', '', '0484-3103266 / 0484-4723266', 'customer.care@numericups.com', ''),
    ('Numeric UPS', 'Level-2', 'Harisha M', '', '9741992893', 'harisha.m@numericups.com', ''),
    ('Numeric UPS', 'Level-2', 'Guhan I', '', '9108002920', 'guhan.i@numericups.com', ''),
    ('Numeric UPS', 'Level-4', 'Karthick N', 'Tech Lead', '9379185233', 'karthick.n@numericups.com', 'Immediate contact person'),
    ('Numeric UPS', 'Level-5', 'Gurusiddaiah', 'Branch Service Manager', '9343705317', 'guru.siddaiah@numericups.com', ''),
    ('Numeric UPS', 'Level-6', 'Jayaram Singh', 'Regional Service Head', '9345956134', 'jayaramsingh.mohan@numericups.com', ''),

    # --- Vertiv ---
    ('Vertiv', 'Escalation-1', 'Mahdoar Wadekar', '', '7045588789', 'Mahodar.wadekar@vertiv.com', 'Immediate contact person'),
    ('Vertiv', 'Escalation-2', 'Prasanna Kolhapur', '', '9845447051', '', ''),
    ('Vertiv', 'Escalation-3', 'Aninday Nag', '', '7400059774', '', ''),
    ('Vertiv', 'HO - Smart Solutions', 'Shrivithal Joshi', '', '9920125779', '', ''),
    ('Vertiv', '', 'Balaji Mukesh', '', '8904480250', '', 'Immediate contact person'),
    ('Vertiv CRV', '2nd level', 'Basheer Mohammed', 'Service Lead-Operations', '', '', ''),
    ('Vertiv CRV', '3rd level', 'Kottaidurai', 'Manager-South', '', '', ''),
    ('Vertiv CRV', '4th level', 'Arunkumar R', 'Senior Manager-South', '', '', ''),
    ('Vertiv CRV', '5th level', 'Anindya Nag', 'Senior Director-South', '', '', ''),

    # --- SIPL (Softlabs Infotech) ---
    ('SIPL', 'Level-1', 'Ashutosh Karol', 'PM/SPOC', '8826133001', '', ''),
    ('SIPL', 'Level-1', 'Shiv Raj', 'Tech Manager', '9958830199', '', ''),
    ('SIPL', 'Level-2', 'Vikram Singh', 'Engineering Head', '9266236333', '', ''),
    ('SIPL', 'Level-3', 'Gopal Mashwari', 'Director', '9871213939', '', ''),
    ('SIPL', 'Level-3', 'Munish Paul Sharma', '', '9811684093', '', ''),

    # --- Rittal ---
    ('Rittal', 'L1', 'Mr. Veerayya', '', '+91 73873 50104', 'veerayya.n@rittal-india.com', ''),
    ('Rittal', 'L1', 'Mr. Rajashekara Reddy', '', '+91 9342581949', 'rajashekara.r@rittal-india.com', ''),
    ('Rittal', 'L1', 'Mr. Govind', '', '+91 93126 26465', 'govind.r@rittal-india.com', ''),
    ('Rittal', 'L1', 'Mr. Sandesh Prabhu', '', '+91 84339 22890', 'sandesh.p@rittal-india.com', ''),
    ('Rittal', 'L1', 'Mr. Vinay H.P', '', '+91 80500 01130', 'vinay.hp@rittal-india.com', ''),
    ('Rittal', 'L1', 'Ms. Prathibha', '', '+91 8971933238', 'Prathibha.k@rittal-india.com', ''),
    ('Rittal', '', 'Toll-Free', '', '1800 4191 065', 'service@rittal-india.com', ''),
    ('Rittal', '', 'K Mohammed Farhan Ahmed', '', '9342451183', '', 'Immediate contact person'),

    # --- CPWD Electrical Maintenance Team ---
    ('CPWD Electrical Maintenance', '', 'Lokesh Kumar (Gunda)', 'Maintenance Engineer', '9900962003', '', ''),
    ('CPWD Electrical Maintenance', 'General Shift', 'Manoj', 'Generator Operator cum Electrician', '8970916538', '', 'onsite for NDC DRS, Bengaluru'),
    ('CPWD Electrical Maintenance', 'Night Shift', 'Narendra', 'Generator Operator cum Electrician', '9663737765', '', 'onsite for NDC DRS, Bengaluru'),

    # --- CPWD Officers ---
    ('CPWD Officers', '', 'Kamal Agarwal', 'Chief Engineer', '9460144773', '', ''),
    ('CPWD Officers', '', 'Ramesh A Naik', 'Executive Engineer (Elect)', '9482677986', '', ''),
    ('CPWD Officers', '', 'Rajeesh', 'Assistant Engineer (Elect)', '8547605556', '', ''),
    ('CPWD Officers', '', 'Kishore Kumar S', 'Junior Engineer (Elect)', '8919306682', '', ''),
    ('CPWD Officers', '', 'Abhishek Katri', 'Executive Engineer (Civil)', '8587995253', '', ''),
    ('CPWD Officers', '', 'Kuppusamy', 'Assistant Engineer (Civil)', '9500115054', '', ''),
    ('CPWD Officers', '', 'Kiran Kumar', 'Junior Engineer (Civil)', '9490250607', '', ''),

    # --- Miscellaneous: BMS / CCTV / AC / Fire / Pest ---
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Rajeev Gupta', 'Innov Controls - BMS', '7979811481', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Harisha M', 'Numeric - UPS', '9741992893', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'D. Vijaya Gopal', 'SPS Innovation - CCTV', '9964447720', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Shilpa', 'Blue Star - AC', '9845699454', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Sivasankar V / Kamal Raj', 'SVS Enterprises Bangalore - Fire alarm & suppression system service', '8050585734', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Thangadurai', 'Penial Pest Control - pest control (Rat Trap)', '9845295549', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Shri Mubarak Ali', 'Claimaveneta - PAC', '9035714539', '', ''),
    ('Miscellaneous (BMS/CCTV/AC/Fire/Pest)', '', 'Jayanagar Fire Station, Bannerghatta Road', 'Fire Station', '8022971519', '', 'Fire Station, Jayanagar (101/112)'),

    # --- Security and Access Failure Scenarios (sub-scenario level, from B10 detail sheet) ---
    ('B10 Security - SIEM/DLP Failures', '', 'Softlab Infotech Pvt Ltd', 'Trellix support case', '8000502088', 'thrive-case@mail.thrive.trellix.com', 'SIEM Event/Log/Security Manager/Correlation Engine, DLP Email/Web/Monitor failures'),
    ('B10 Security - Network Device Controller Failure', '', 'U.P. Raju', 'Railtel Corporation of India', '9704333680 / +91-9849019407', 'ibwnocsc@railtelindia.com', 'CKT Id: 551481(Internet), 551483(MPLS)'),
    ('B10 Security - Authentication System Failure', '', 'Rahul Prasad / Neeraj Kumar', 'Operational Manager, AGM/DGM Bharat Electronics Ltd', '8827943044 / 8618605466', 'rahul.prasad@bel.co.in', 'Jalahalli Bangalore 560013'),
    ('B10 Security - Access Control Failure', '', 'Arul Kumar', '', '9900522228', 'arul@spsinnovations.com', '# 378, 1st Floor, Opp Kundan Electronics, Rajajinagar, Bangalore 560 010'),
    ('B10 Security - Post-Incident Review', '', 'Rahul Prasad / Neeraj Kumar', 'Operational Manager, AGM/DGM Bharat Electronics Ltd', '8827943044 / 8618605466', 'rahul.prasad@bel.co.in', ''),

    # --- Officers Contacts (NDC-DRS-BLR) ---
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Vijay Atmaram Ahire', 'TD', '9819704637', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'T. Gnanavel', 'JD (IT)', '9999474419', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Nancy Johns', 'DD (IT)', '9495948309', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Vijay Kumar Malothu', 'AD (IT)', '9502433495', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Harpreet Kaur', 'AD (IT)', '8860186373', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Marykutty George', 'AD (IT)', '9446354828', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'S. Dharani', 'DPA Gr-B', '9480631788', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Kanchana Seshakumar', 'DPA Gr-B', '9738359672', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'K.C. Suryanarayana', 'DPA Gr-B', '8073054596', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'T.K. Sreedhar', 'DPA Gr-B', '9880622408', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Suma V K Swamy', 'DPA Gr-B', '9448352306', '', ''),
    ('Officers Contacts (NDC-DRS-BLR)', '', 'Sirigiri Sreeramulu', 'DPA Gr-B', '9632177168', '', ''),

    # --- DCO Karnataka ---
    ('DCO Karnataka', '', 'Ramachandran R (IAS)', 'Director', '7760079472', '', ''),
    ('DCO Karnataka', '', 'D. Helen Premakumari', 'DRG (C & T)', '9945790036', '', ''),
    ('DCO Karnataka', '', 'K. Sakthi Kumar', 'JDCO', '9940654240', '', ''),
    ('DCO Karnataka', '', 'Aswani Kumar P.M.', 'JDCO', '9846461660', '', ''),
    ('DCO Karnataka', '', 'K. Gnanaprakasam', 'DDCO', '9080018842', '', ''),
    ('DCO Karnataka', '', 'B. Sundar Rajan', 'DDCO', '9894578189', '', ''),
    ('DCO Karnataka', '', 'Jayashree Kumaran', 'Stenographer GR.I', '8150968601', '', ''),
    ('DCO Karnataka', '', 'Shalma T', 'SI GR.II', '9495083441', '', ''),
]
