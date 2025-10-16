-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Oct 16, 2025 at 02:21 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.0.30

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `voice_box`
--

-- --------------------------------------------------------

--
-- Table structure for table `candidates`
--

CREATE TABLE `candidates` (
  `candidates_id` int(11) NOT NULL,
  `election_id` int(11) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `position` varchar(100) NOT NULL,
  `party` varchar(100) DEFAULT NULL,
  `votes` int(11) DEFAULT 0,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=cp1250 COLLATE=cp1250_bin;

--
-- Dumping data for table `candidates`
--

INSERT INTO `candidates` (`candidates_id`, `election_id`, `full_name`, `position`, `party`, `votes`, `created_at`) VALUES
(2, 1, 'John Doe', 'President', 'Party A', NULL, '2025-10-08 13:12:37'),
(5, 1, 'Janna Poe', 'President', 'Party B', NULL, '2025-10-08 13:56:50'),
(6, 1, 'Carl Cruz', 'President', 'Party C', NULL, '2025-10-08 13:57:43'),
(7, 1, 'James Reid', 'Vice President', 'Party A', NULL, '2025-10-08 13:58:30'),
(8, 1, 'Grace Smith', 'Vice President', 'Party B', NULL, '2025-10-09 23:04:01'),
(9, 1, 'Aesah Mendiola', 'Vice President', 'Party C', NULL, '2025-10-09 23:04:55'),
(10, 1, 'Cardi B', 'Secretary', 'Party A', NULL, '2025-10-09 23:05:29'),
(11, 1, 'Peter Parker', 'Secretary', 'Party B', NULL, '2025-10-09 23:05:58'),
(12, 1, 'Arljhun Cadiente', 'Secretary', 'Party C', NULL, '2025-10-09 23:07:10'),
(13, 1, 'Jenny Kim', 'Treasurer', 'Party A', NULL, '2025-10-09 23:08:29'),
(14, 1, 'Darcy Chan', 'Treasurer', 'Party B', NULL, '2025-10-09 23:09:14'),
(15, 1, 'Xavier Garcia', 'Treasurer', 'Party C', NULL, '2025-10-09 23:10:34');

-- --------------------------------------------------------

--
-- Table structure for table `elections`
--

CREATE TABLE `elections` (
  `elections_id` int(11) NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` text DEFAULT NULL,
  `status` enum('upcoming','ongoing','completed') DEFAULT 'upcoming',
  `start_date` date DEFAULT NULL,
  `end_date` date DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=cp1250 COLLATE=cp1250_bin;

--
-- Dumping data for table `elections`
--

INSERT INTO `elections` (`elections_id`, `title`, `description`, `status`, `start_date`, `end_date`, `created_at`) VALUES
(1, 'CSG-Counsil Election (2025 - 2026)', 'Election for School year 2025 - 2026', 'ongoing', '2025-10-08', '2025-10-12', '2025-10-08 13:09:05'),
(3, 'CSG-Counsil Election (2026 - 2027)', 'happy bday', 'upcoming', '2025-04-18', '2025-04-19', '2025-10-09 05:20:44');

-- --------------------------------------------------------

--
-- Table structure for table `results`
--

CREATE TABLE `results` (
  `results_id` int(11) NOT NULL,
  `election_id` int(11) NOT NULL,
  `candidate_id` int(11) NOT NULL,
  `total_votes` int(11) DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=cp1250 COLLATE=cp1250_bin;

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `users_id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `full_name` varchar(100) NOT NULL,
  `year_level` varchar(50) DEFAULT NULL,
  `role` enum('admin','user') DEFAULT 'user',
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=cp1250 COLLATE=cp1250_bin;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`users_id`, `username`, `password`, `full_name`, `year_level`, `role`, `created_at`) VALUES
(4, '547343', '$2y$10$8E9RTmagcAzquZQUf5ozCO3XS1EtNuKNnRC16Kj/IHqeGfKMq1Mky', 'Ryle Joshua Dolino', '3rd Year', 'user', '2025-10-07 11:38:46'),
(5, '567473', '$2y$10$GvHCNi3Kq9J15I162BloXODkWF7YBZXphJ1qMN8tW5ucM27pH9ZEq', 'Jairah Chariz Dolino', '1st Year', 'user', '2025-10-08 00:39:16'),
(6, '549040', '$2y$10$lUpxujHWX2wBMdBitylsl.l5EhTWQfAAmO8ih0jFT5j5cqA0N87py', 'Casandra Ella Diog', '3rd Year', 'user', '2025-10-08 00:43:56'),
(7, '549110', 'Denderes', 'Aesah Binsaif Enderes', '3rd Year', 'user', '2025-10-08 00:46:27'),
(8, '551505', 'MaamNora', 'Alexandra Marie Apas', '3rd Year', 'user', '2025-10-08 00:49:52'),
(9, 'admin', 'admin123', 'Administrator', 'N/A', 'admin', '2025-10-08 01:09:25'),
(10, '549295', 'qwerty', 'Tia Shainna Arcena', '3rd Year', 'user', '2025-10-08 01:19:03'),
(11, '549099', '123456', 'Louise Albert Orcullo', '3rd Year', 'user', '2025-10-08 01:36:57'),
(12, '546624', '12345', 'Stefany Ordaniza', '2nd Year', 'user', '2025-10-08 03:43:44'),
(13, '546121', '09876', 'Ken Lester Bernaldez', '3rd Year', 'user', '2025-10-08 08:29:29'),
(14, '547871', '123456', 'Cedric Dale Israel', '3rd Year', 'user', '2025-10-08 12:07:18'),
(15, '543987', '', 'Arve Jean Ortiz', '2nd Year', 'user', '2025-10-08 13:38:56'),
(16, '555555', '123', 'Mark Garcia', '2nd Year', 'user', '2025-10-14 10:33:21');

-- --------------------------------------------------------

--
-- Table structure for table `votes`
--

CREATE TABLE `votes` (
  `voters_id` int(11) NOT NULL,
  `username` varchar(100) NOT NULL,
  `election_id` int(11) NOT NULL,
  `candidate_id` int(11) NOT NULL,
  `position` int(11) NOT NULL,
  `vote_time` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=cp1250 COLLATE=cp1250_bin;

--
-- Dumping data for table `votes`
--

INSERT INTO `votes` (`voters_id`, `username`, `election_id`, `candidate_id`, `position`, `vote_time`) VALUES
(1, '549110', 3, 6, 0, '2025-10-09 21:16:25'),
(3, '549110', 0, 7, 0, '2025-10-10 06:49:11'),
(4, '551505', 0, 2, 0, '2025-10-10 07:35:42'),
(5, '551505', 0, 11, 0, '2025-10-10 07:35:57'),
(6, '551505', 0, 13, 0, '2025-10-10 07:36:24'),
(7, '551505', 0, 9, 0, '2025-10-10 07:36:33'),
(8, '549110', 0, 11, 0, '2025-10-10 08:00:52'),
(9, '549110', 0, 13, 0, '2025-10-10 08:01:00'),
(10, '549110', 0, 9, 0, '2025-10-10 08:01:07'),
(11, '549295', 0, 6, 0, '2025-10-10 08:09:13'),
(12, '549295', 0, 12, 0, '2025-10-10 08:09:19'),
(13, '549295', 0, 13, 0, '2025-10-10 08:09:29'),
(14, '549295', 0, 9, 0, '2025-10-10 08:09:33'),
(15, '555555', 0, 6, 0, '2025-10-14 18:34:37'),
(16, '555555', 0, 10, 0, '2025-10-14 18:34:46'),
(17, '555555', 0, 13, 0, '2025-10-14 18:34:53'),
(18, '555555', 0, 8, 0, '2025-10-14 18:34:58');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `candidates`
--
ALTER TABLE `candidates`
  ADD PRIMARY KEY (`candidates_id`),
  ADD KEY `election_id` (`election_id`);

--
-- Indexes for table `elections`
--
ALTER TABLE `elections`
  ADD PRIMARY KEY (`elections_id`);

--
-- Indexes for table `results`
--
ALTER TABLE `results`
  ADD PRIMARY KEY (`results_id`),
  ADD KEY `election_id` (`election_id`),
  ADD KEY `candidate_id` (`candidate_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`users_id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- Indexes for table `votes`
--
ALTER TABLE `votes`
  ADD PRIMARY KEY (`voters_id`),
  ADD KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `candidates`
--
ALTER TABLE `candidates`
  MODIFY `candidates_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `elections`
--
ALTER TABLE `elections`
  MODIFY `elections_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `results`
--
ALTER TABLE `results`
  MODIFY `results_id` int(11) NOT NULL AUTO_INCREMENT;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `users_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=17;

--
-- AUTO_INCREMENT for table `votes`
--
ALTER TABLE `votes`
  MODIFY `voters_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=19;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `candidates`
--
ALTER TABLE `candidates`
  ADD CONSTRAINT `candidates_ibfk_1` FOREIGN KEY (`election_id`) REFERENCES `elections` (`elections_id`) ON DELETE CASCADE;

--
-- Constraints for table `results`
--
ALTER TABLE `results`
  ADD CONSTRAINT `results_ibfk_1` FOREIGN KEY (`election_id`) REFERENCES `elections` (`elections_id`) ON DELETE CASCADE,
  ADD CONSTRAINT `results_ibfk_2` FOREIGN KEY (`candidate_id`) REFERENCES `candidates` (`candidates_id`) ON DELETE CASCADE;

--
-- Constraints for table `votes`
--
ALTER TABLE `votes`
  ADD CONSTRAINT `votes_ibfk_1` FOREIGN KEY (`username`) REFERENCES `users` (`username`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
