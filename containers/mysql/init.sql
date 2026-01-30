CREATE DATABASE IF NOT EXISTS my_db;

USE my_db;

CREATE TABLE IF NOT EXISTS images (
    id CHAR(20) PRIMARY KEY,
    corners TEXT,
    sfen TEXT
);