CREATE DATABASE IF NOT EXISTS trace_archive CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE trace_archive;

CREATE TABLE IF NOT EXISTS experiences (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  title VARCHAR(255) NOT NULL,
  problem TEXT NOT NULL,
  analysis_process MEDIUMTEXT NOT NULL,
  solution MEDIUMTEXT NOT NULL,
  takeaways TEXT NOT NULL,
  tags_json JSON NOT NULL,
  author VARCHAR(64) NOT NULL,
  status TINYINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_exp_status_updated (status, updated_at),
  KEY idx_exp_author (author)
);

CREATE TABLE IF NOT EXISTS experience_chunks (
  id BIGINT PRIMARY KEY AUTO_INCREMENT,
  experience_id BIGINT NOT NULL,
  chunk_index INT NOT NULL,
  chunk_text MEDIUMTEXT NOT NULL,
  tags_json JSON NOT NULL,
  embedding_json JSON NOT NULL,
  token_count INT NOT NULL DEFAULT 0,
  status TINYINT NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  KEY idx_chunk_expid (experience_id),
  KEY idx_chunk_status_updated (status, updated_at),
  CONSTRAINT fk_chunk_experience FOREIGN KEY (experience_id) REFERENCES experiences(id) ON DELETE CASCADE
);
