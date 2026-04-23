CREATE TABLE USERS (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'user'
);
INSERT INTO USERS (username, password_hash, role)
VALUES ('admin', '$2b$12$KIXQwQwQwQwQwQwQwQwQwOQwQwQwQwQwQwQwQwQwQwQwQwQwQwQwQwQw', 'admin')
ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash), role=VALUES(role);
