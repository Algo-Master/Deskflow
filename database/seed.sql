-- Demo users for DeskFlow.
-- One IT Admin, two IT Agents, two Employees — enough to demo every role
-- the moment the server starts.
--
-- OTP login is mocked (any 4-digit number is accepted), so no passwords
-- or hashes are stored. The PO + BA names from BRD §2 are used where
-- they fit; the rest are fictional placeholders.

INSERT INTO users (employee_id, name,         email,                       mobile,       role) VALUES
    ('EMP-100',                'Arun Pillai', 'arun.pillai@techcorp.com',  '9000000100', 'IT Admin'),
    ('EMP-200',                'Amit Shah',   'amit.shah@techcorp.com',    '9000000200', 'IT Agent'),
    ('EMP-201',                'Priya Nair',  'priya.nair@techcorp.com',   '9000000201', 'IT Agent'),
    ('EMP-001',                'Ravi Kumar',  'ravi.kumar@techcorp.com',   '9000000001', 'Employee'),
    ('EMP-002',                'Meena Joshi', 'meena.joshi@techcorp.com',  '9000000002', 'Employee');
