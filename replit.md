# Overview

This is a Discord bot for managing Albion Online guild operations. The bot provides automated guild member verification, resource node tracking, member registration, and administrative commands. It integrates with the Albion Online API to verify player guild membership and manage Discord roles based on in-game status.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Discord.py**: Uses the modern discord.py library with slash commands (app_commands) for user interactions
- **Cog-based Architecture**: Modular design with separate cogs for different functionalities:
  - `admin_commands.py`: Administrative utilities and role management
  - `guild_management.py`: Guild member verification and monitoring
  - `member_registration.py`: Player registration and role assignment
  - `node_management.py`: Resource node tracking and notifications
  - `raffle_commands.py`: Discord server engagement features

## Data Storage
- **JSON File Storage**: Simple file-based persistence using two main data files:
  - `nodes.json`: Stores resource node information (map, tier, unlock time, resource type)
  - `registrations.json`: Maps Discord users to Albion Online player IDs
- **Custom Bot Class**: Extends `commands.Bot` with built-in data loading/saving methods

## Authentication & Authorization
- **Role-based Access Control**: Different permission levels using Discord role IDs:
  - Admin roles for sensitive operations
  - Member roles for guild members
  - Ally roles for alliance members
  - Node-specific roles for resource management
- **Environment-based Configuration**: All sensitive data stored in environment variables

## External API Integration
- **Albion Online API**: Real-time verification of player guild membership and game statistics
- **Async HTTP Client**: Uses `aiohttp` for non-blocking API requests to maintain bot responsiveness

## Command System
- **Slash Commands**: Modern Discord slash command interface for better user experience
- **Permission Decorators**: Custom check functions to restrict command access based on user roles
- **Deferred Responses**: Handles long-running operations (like API calls) with proper Discord interaction patterns

## Resource Management
- **Node Tracking**: Automated tracking of resource nodes with tier information and unlock timers
- **Autocomplete**: Dynamic suggestions for map names and resource types
- **Time Parsing**: Flexible time input parsing supporting various formats (hours, minutes, seconds)

# External Dependencies

## Discord Integration
- **discord.py**: Primary library for Discord bot functionality and slash commands
- **Discord Guild Management**: Role assignment, nickname management, and server administration

## Albion Online API
- **Player Search API**: `https://gameinfo.albiononline.com/api/gameinfo/search`
- **Real-time Verification**: Checks player guild membership and alliance status

## Infrastructure
- **Environment Variables**: Configuration management using `python-dotenv`
- **File System**: JSON file storage for persistent data
- **Async Runtime**: Built on asyncio for concurrent operations

## Third-party Libraries
- **aiohttp**: HTTP client for external API requests
- **python-dotenv**: Environment variable management
- **Standard Library**: JSON, datetime, os, asyncio, random for core functionality