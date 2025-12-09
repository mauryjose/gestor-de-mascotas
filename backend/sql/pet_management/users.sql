/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

CREATE TABLE IF NOT EXISTS `users` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(100) NOT NULL,
  `email` varchar(100) NOT NULL,
  `password_hash` varchar(255) NOT NULL,
  `role` enum('admin','veterinarian','owner') NOT NULL DEFAULT 'owner',
  `verified` tinyint(1) DEFAULT 0,
  `verification_token` varchar(255) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `updated_at` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp(),
  PRIMARY KEY (`id`),
  UNIQUE KEY `email` (`email`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

INSERT INTO `users` (`id`, `name`, `email`, `password_hash`, `role`, `verified`, `verification_token`, `created_at`, `updated_at`) VALUES
	(1, 'Admin', 'admin@petmanager.com', '$argon2id$v=19$m=65536,t=3,p=4$NIbQmhOiVGrN+b93LiXknA$2MZOISjOKuKg4iC0QBmZywJLu2SfryeEPu3kzPZSlE0', 'admin', 1, NULL, '2025-12-01 21:12:06', '2025-12-01 21:46:06'),
	(4, 'mauricio silebi', 'moonlightcommunity2@gmail.com', '$argon2id$v=19$m=65536,t=3,p=4$NIbQmhOiVGrN+b93LiXknA$2MZOISjOKuKg4iC0QBmZywJLu2SfryeEPu3kzPZSlE0', 'owner', 1, NULL, '2025-12-01 21:38:48', '2025-12-01 21:39:13'),
	(5, 'mauricio silebi2', 'mauriciosilebicabrera@gmail.com', '$argon2id$v=19$m=65536,t=3,p=4$staa835PyVnLeS9lLOX83w$lJ0XQ8QEla324moqBq0IWz0S3VBE2IBza5KKM9TXsmA', 'veterinarian', 1, NULL, '2025-12-01 21:53:31', '2025-12-01 21:53:44');

/*!40103 SET TIME_ZONE=IFNULL(@OLD_TIME_ZONE, 'system') */;
/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IFNULL(@OLD_FOREIGN_KEY_CHECKS, 1) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40111 SET SQL_NOTES=IFNULL(@OLD_SQL_NOTES, 1) */;
