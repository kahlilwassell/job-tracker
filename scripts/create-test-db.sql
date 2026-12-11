-- Runs once when the Postgres volume is first created. pytest uses this separate database.
CREATE DATABASE jobtracker_test OWNER jobtracker;
