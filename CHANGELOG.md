# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [0.1.0] - 2026-03-29

### Added

- Scheduled Telegram posts with configurable timezone and interval
- Round-robin author rotation across multiple stihi.ru authors
- Preference for newly published poems; falls back to random unpublished
- History reset when all poems for an author are exhausted
- Photo post if image available, text post otherwise
- Persistent JSON state across restarts
- Docker containerization
- Railway cloud deployment support
