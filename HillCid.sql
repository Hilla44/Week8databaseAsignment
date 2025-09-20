-- Table: BOOKTABLE


CREATE DATABASE hillCidLB;
USE hillCidLB;


-- CREATE TABLE BOOKTABLE

CREATE TABLE BOOKTABLE (
    BookID INT PRIMARY KEY,
    Book_Title VARCHAR(255) NOT NULL UNIQUE,
    Writer VARCHAR(100) NOT NULL
);


-- Table: LENDERS_Table
CREATE TABLE LENDERS_Table (
    Lender_ID INT PRIMARY KEY,
    First_name VARCHAR(100) NOT NULL,
    Second_name VARCHAR(100) NOT NULL,
    Book_title VARCHAR(255) NOT NULL,
    BookID INT NOT NULL,
    -- Ensure referential integrity: Links each lending to a specific book
    FOREIGN KEY (BookID) REFERENCES BOOKTABLE(BookID)
);

-- Insert data into BOOKTABLE
INSERT INTO BOOKTABLE (BookID, Book_Title, Writer) VALUES
(1274, 'Laws_of_Human_Nature', 'Robert_Green'),
(1275, 'Think_Big', 'Ben_Carson'),
(1276, 'I_Will_Marry_When_I_Want', 'Ngugi_Wa_Thiongo'),
(1293, '48_Laws_of_Power', 'Robert_Green'),
(1671, 'The_Subconscious_Mind', 'Murphy'),
(1278, 'Caucasian_Chalk_Circle', 'Bertold_Bretch'),
(1269, 'My_Dear_Hamilton', 'Elizabeth_Schuler');

-- Insert data into LENDERS_Table
INSERT INTO LENDERS_Table (First_name, Second_name, Book_title, Lender_ID, BookID) VALUES
('Mary', 'Muiruri', 'Think_Big', 4257, 1275),
('James', 'Wangari', 'The_Subconscious_Mind', 1248, 1671),
('Alex', 'Miwaki', 'Caucasian_Chalk_Circle', 1347, 1278),
('Winnie', 'Kirky', '48_Laws_of_Power', 1675, 1293),
('Onyancha', 'Daniel', 'Laws_of_Human_Nature', 3345, 1274),
('Caleb', 'Osanya', 'My_Dear_Hamilton', 6849, 1269);

