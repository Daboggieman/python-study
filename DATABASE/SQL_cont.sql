-- we are going to create a more complex databse with multiple tables keying into each other and referencing each other
-- this database is going to be for a multi branch company that sales and supplies stationary item


-- create an employee table
CREATE TABLE employee(
	emp_id INT AUTO_INCREMENT UNIQUE,
	first_name VARCHAR(20),
	last_name VARCHAR(20),
	birth_date DATE,
	sex VARCHAR(1),
	yearly_salary INT,
	super_id INT, -- this column is supposed to link to the emp_id (super_id means supervisor_id)
	branch_id INT,	-- this column is also supposed to be linked to the branch table's primary key 
	PRIMARY KEY(emp_id)
	
	-- but at the time of the creation of the employee table the branch table was non existent so there was no way to correctly link/reference the tables
);

-- this is the creation of the branch table,
CREATE TABLE branch(
	branch_id INT PRIMARY KEY AUTO_INCREMENT UNIQUE,
	branch_name VARCHAR(30),
	mgr_id INT,
	mgr_start_date DATE,
	FOREIGN KEY(mgr_id) REFERENCES employee(emp_id) ON DELETE SET NULL -- the mgr_id has been linked/referenced to the emp_id in the employee table
	-- now that the employee and branch tables exist, we can now ALTER the employee table to reference its foreign keys to the branch table
);

-- ALTER the initial employee table to reference the branch table
ALTER TABLE employee
ADD FOREIGN KEY(branch_id)
REFERENCES branch(branch_id)
ON DELETE SET NULL;

-- also ALTER the employee table's super_id to reference the emp_id
ALTER TABLE employee
ADD FOREIGN KEY(super_id)
REFERENCES employee(emp_id)
ON DELETE SET NULL;

-- CREATE more table

CREATE TABLE client(
	client_id INT PRIMARY KEY,
	client_name VARCHAR(50) NOT NULL,
	branch_id INT,
	FOREIGN KEY(branch_id) REFERENCES branch(branch_id)
);

CREATE TABLE works_with(
	emp_id INT,
	client_id INT,
	total_sales INT,
	FOREIGN KEY (emp_id) REFERENCES employee(emp_id),
	FOREIGN KEY (client_id) REFERENCES client(client_id),
	PRIMARY KEY (emp_id, client_id)
);

ALTER TABLE works_with
ADD FOREIGN KEY(emp_id)
REFERENCES employee(emp_id) ON DELETE CASCADE; 

ALTER TABLE works_with
ADD FOREIGN KEY(client_id)
REFERENCES client (client_id) ON DELETE CASCADE; 


CREATE TABLE branch_supplier(
	branch_id INT,
	supplier_name VARCHAR(100),
	supply_type VARCHAR(100),
	FOREIGN KEY (branch_id) REFERENCES branch(branch_id),
	PRIMARY KEY (branch_id, supplier_name)
);

ALTER TABLE branch_supplier 
ADD FOREIGN KEY(branch_id)
REFERENCES branch (branch_id) ON DELETE CASCADE;


-- use this format to update and poulate the tables
INSERT INTO employee(first_name, last_name, birth_date, sex, yearly_salary, super_id, branch_id) VALUES('Josh', 'Porter', '1969-09-05', 'M', 78000, 100, NULL);
INSERT INTO branch VALUES(3, 'Stamford', 106, '1998-02-13');

UPDATE employee
SET super_id = 102
WHERE emp_id = 103 OR emp_id = 104;

DELETE FROM employee
WHERE emp_id = 106;

UPDATE branch
SET mgr_id = 106
WHERE branch_id = 3;

INSERT INTO employee VALUES(108, 'Jim', 'Halpert', '1978-10-01', 'M', 71000, 106, 3);

INSERT INTO client VALUES(406, 'FedEx', 2);

INSERT INTO works_with VALUES(105, 406, 130000)

INSERT INTO branch_supplier VALUES(3, 'Stamford Labels', 'Custom Forms');

UPDATE branch_supplier
SET supply_type = 'Custom Forms'
WHERE supplier_name = 'J.T Forms & papers';

DESCRIBE works_with;

SELECT * FROM employee;
SELECT * FROM branch;
SELECT * FROM client;
SELECT * FROM works_with; 
SELECT * FROM branch_supplier;


-- that was quite a lot of work but we are don populating the database, now, let get back to work on operations on the database



