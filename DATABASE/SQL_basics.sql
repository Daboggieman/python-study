-- BASICS OF SQL QUERY





-- create a database table
CREATE TABLE test_database5(
	test_id INT AUTO_INCREMENT,
	test_name VARCHAR(30) NOT NULL, -- insert a key with whose column can never be empty
	test_email VARCHAR(30) UNIQUE, -- insert a key whose values in each row must be unique( no duplicated entry in that column), but u can leave it null
	PRIMARY KEY (test_id)
);


DROP TABLE test_database5

-- alter a table by adding a new key to it
ALTER TABLE test_database5 ADD test_balance DECIMAL(10, 2);

-- alter a table by deleting a key column
ALTER TABLE test_database5 DROP COLUMN real_email;

-- alter a table by adding a new column key to it and setting its value to be unique and never null
ALTER TABLE test_database5 ADD real_email VARCHAR(30) NOT NULL UNIQUE;

ALTER TABLE test_database5 ADD nationality VARCHAR(20) DEFAULT 'Nigerian'

-- another means to alter a table and drop a key column without having to use COLUMN 
ALTER TABLE test_database5 DROP test_email;

-- insert a data row into a table
INSERT INTO test_database5(test_name, test_email, test_balance, real_email) VALUES('Naomi', 'test25@email2.com', 545600.33, 'naomiogah2@email.com');
INSERT INTO test_database5(test_name, test_email, test_balance, real_email) VALUES('micheal', 'test7@email7.com', 678600.33, 'mike@email.com');
INSERT INTO test_database5(test_name, test_email, test_balance, real_email) VALUES('rapheal', 'test3@email3.com', 72734300.33, 'unccn@email.com');
INSERT INTO test_database5(test_name, test_email, test_balance, real_email) VALUES('roland', 'test5@email5.com', 5545600.33, 'rolandogah@email.com');
INSERT INTO test_database5(test_name, test_email, test_balance, real_email, nationality) VALUES('olivia', 'testolivia@email5.com', 5545600.33, 'oliviaogenyi@email.com', 'swedish');


-- insert a data row into a table with specific defined  keys to insert
INSERT INTO test_database5 (test_name, test_email, test_balance, real_email) VALUES ('Naomi', 'test2@email2.com', 545600.33, 'naomiogah@email.com');


-- delete a specified row, specify with its uniques primary value
DELETE FROM test_database5 WHERE test_id = 4;


-- select/fetch/return all the values * of the table
SELECT * FROM test_database5;

-- describe the properties of a table
DESCRIBE test_database5;



-- FROM HERE DOWNWARDS WE RUN UPDATE AND DELETE



UPDATE test_database5 -- specify the table to edit/update
SET nationality = 'werey' -- specify the edit/update to be made
WHERE test_name = 'roland'  -- set a condition to apply this edit/update,, if u wish to update the entire key column to the new SET, then emit this part(WHERE)

UPDATE test_database5
SET real_email = 'EMPTY'
WHERE nationality = 'swedish'

UPDATE test_database5
SET test_balance = 0
WHERE nationality <> 'Nigerian' OR real_email = 'EMPTY' -- set multiple conditions

-- INSERT INTO test_database5 VALUES ()

-- u can also set multiple update/edit at a go, connected to whatever condition u want to set, but seperate the multiple edits/updates by a comma(,)
UPDATE test_database5
SET test_name = 'Owei', test_email = 'oweiemail@test.com', real_email = 'oweiemail@real.com'
WHERE test_id = 1;

SELECT * FROM test_database5;

-- DELETE
-- u can delete from a database table by using the DELETE functions as such

DELETE FROM test_database4; -- this would delete all values in all columns in the test_database4

-- but u can be specific with the deletion assigning conditions to the delete function

DELETE FROM test_database5 
WHERE test_name NOT IN ('rapheal','roland','Naomi','olivia');


-- QUERYING DATABASES
     -- USING THE SELECT KEYWORD (the select keyword is used to query the databse for information)

SELECT *
FROM test_database5;
-- the above command can be read as SELECT everything(*) from the test_database5 table, the * (asterik) is used to signify that u want all the data from all the colums in the defined table

-- you could specify the data/row/condition u want to get from the database table instead of using the *

SELECT test_name
FROM test_database5;

SELECT test_email, test_balance
FROM test_database5;

-- you could also prepen the name of the table from which u wish to get your data from instead of using the FROM keyword

SELECT test_email, test_name
FROM test_database5
ORDER BY test_name DESC; -- you can also arrange them by oredr of ascending value by including the 'ASC' keyword or by descending value by including the 'DESC' keyword

-- you can also limit the number of results u get, like TRUNCATING the returning result
SELECT *
FROM test_database5
ORDER BY test_id DESC 
LIMIT 3; -- include a limit

-- you can also attach a condition to the values returned as we did in the UPDATE and DELETE condition
SELECT *
FROM test_database5
WHERE test_balance = 0 -- you could use a single condition or multiple condition
ORDER BY test_id DESC;

SELECT * FROM test_database5; -- ignore this

SELECT test_name, nationality -- you could still specify the columns to return
FROM test_database5
WHERE test_balance = 0 
ORDER BY test_id DESC;

-- there are other operators in SQL other than '=', 'AND' and 'OR'
-- they are {'=':equal to, '<>':not equal to , '>=' greater or equal to, '<=': less or equal to, '<':less than, '>':greater than, 'AND', 'OR'}













