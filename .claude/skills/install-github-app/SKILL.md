---
name: install-github-app
description: Guide for installing and configuring GitHub Apps for the repository. Use when user wants to add GitHub App integrations like Actions, Dependabot, or third-party apps.
---

# GitHub App Installation Guide

This skill provides step-by-step instructions for installing GitHub Apps to the repository.

## Prerequisites

Before installing any GitHub App:
1. Ensure you have admin permissions on the repository
2. Verify the repository remote URL is set correctly:
   ```bash
   git remote -v
   ```
3. Ensure you're authenticated with GitHub (gh CLI or browser)

## Common GitHub Apps

### 1. GitHub Actions
**Purpose**: CI/CD automation, workflows, testing
**Pre-installed**: GitHub Actions is available by default on all GitHub repositories

**Setup**:
1. Create `.github/workflows/` directory
2. Add workflow YAML files (e.g., `.github/workflows/ci.yml`)
3. Push to repository - Actions will automatically run

**Example workflow**:
```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: npm test
```

### 2. Dependabot
**Purpose**: Automated dependency updates and security alerts
**Pre-installed**: Available by default, needs configuration

**Setup**:
1. Create `.github/dependabot.yml`:
```yaml
version: 2
updates:
  - package-ecosystem: "npm"
    directory: "/client"
    schedule:
      interval: "weekly"
  - package-ecosystem: "pip"
    directory: "/server"
    schedule:
      interval: "weekly"
```
2. Push to repository
3. Dependabot will start scanning and creating PRs

### 3. Third-Party GitHub Apps

**Installation Methods**:

#### Method A: GitHub Web Interface
1. Navigate to GitHub repository settings
2. Click "Integrations" → "GitHub Apps"
3. Click "Add GitHub App" or browse GitHub Marketplace
4. Select the app and click "Install"
5. Choose repositories (all or specific)
6. Grant required permissions
7. Complete any app-specific configuration

#### Method B: GitHub Marketplace
1. Visit https://github.com/marketplace
2. Search for the desired app
3. Click "Set up a plan" (free or paid)
4. Select repositories to install
5. Review permissions and click "Install"

#### Method C: Direct App Installation URL
If you have the app installation URL:
1. Visit the URL (e.g., `https://github.com/apps/APP_NAME/installations/new`)
2. Select repository
3. Approve permissions

## Verification

After installation, verify the app is working:

### Check Installed Apps
```bash
# Using gh CLI
gh api /repos/OWNER/REPO/installations

# Or via web interface:
# Settings → Integrations → Installed GitHub Apps
```

### Check App Permissions
```bash
# List app installations with permissions
gh api /repos/OWNER/REPO/installations --jq '.[].app_slug'
```

## Popular Apps for Development Workflows

### Code Quality
- **CodeQL**: Security scanning and analysis
- **SonarCloud**: Code quality and security
- **Codecov**: Code coverage tracking

### CI/CD
- **GitHub Actions**: Native CI/CD
- **CircleCI**: CI/CD pipeline
- **Travis CI**: Continuous integration

### Project Management
- **ZenHub**: Agile project management
- **Linear**: Issue tracking
- **Jira**: Project tracking integration

### Automation
- **Renovate**: Dependency updates (alternative to Dependabot)
- **Mergify**: PR automation
- **Probot**: Custom automation bots

### Security
- **Snyk**: Vulnerability scanning
- **GitGuardian**: Secret detection
- **Dependabot**: Dependency security alerts

## Configuration Best Practices

1. **Principle of Least Privilege**: Only grant permissions the app actually needs
2. **Review Permissions**: Carefully review what the app can access
3. **Audit Regularly**: Periodically review installed apps and remove unused ones
4. **Test in Development**: Install apps on test repos first when possible
5. **Document Configuration**: Add app configuration files to version control

## Troubleshooting

### App Not Working After Installation
1. Check app permissions in Settings → Integrations
2. Verify app has access to the repository
3. Check app logs (if available)
4. Re-install the app if needed

### Permission Errors
1. Verify you have admin access to the repository
2. Check if organization policies restrict app installations
3. Contact organization admin if needed

### App Configuration Issues
1. Check for required configuration files (e.g., `.github/dependabot.yml`)
2. Validate YAML/JSON syntax in configuration files
3. Review app-specific documentation for setup requirements

## Removing GitHub Apps

### Via Web Interface
1. Go to Settings → Integrations
2. Find the app under "Installed GitHub Apps"
3. Click "Configure"
4. Scroll to "Uninstall" section
5. Click "Uninstall" and confirm

### Via gh CLI
```bash
# List installations
gh api /user/installations --jq '.installations[] | {id, app_slug}'

# Uninstall (requires installation ID)
gh api -X DELETE /user/installations/INSTALLATION_ID
```

## GitHub App vs OAuth App

**GitHub App** (Recommended):
- Fine-grained permissions
- Can act as bot account
- Better for automation and integrations

**OAuth App**:
- Acts as the user
- Broader permissions
- Good for user-facing applications

For CI/CD and automation, prefer GitHub Apps.

## Project-Specific Apps

For this Factory Inventory Management System, consider:

1. **GitHub Actions** - For running tests and deployment
   - Already available, just add workflow files
2. **Dependabot** - For npm and pip dependency updates
   - Add `.github/dependabot.yml` configuration
3. **CodeQL** - For security scanning (Python + JavaScript)
   - Enable in Security → Code scanning
4. **Codecov** - For test coverage tracking
   - Install from GitHub Marketplace

## Example: Setting Up GitHub Actions

```bash
# Create workflows directory
mkdir -p .github/workflows

# Create a basic CI workflow
cat > .github/workflows/ci.yml << 'EOF'
name: CI
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  frontend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Node
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      - name: Install dependencies
        run: cd client && npm install
      - name: Run tests
        run: cd client && npm test

  backend:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'
      - name: Install dependencies
        run: cd server && pip install -e .
      - name: Run tests
        run: cd server && pytest
EOF

# Commit and push
git add .github/workflows/ci.yml
git commit -m "Add CI workflow"
git push
```

## Example: Setting Up Dependabot

```bash
# Create dependabot configuration
mkdir -p .github
cat > .github/dependabot.yml << 'EOF'
version: 2
updates:
  # Frontend dependencies
  - package-ecosystem: "npm"
    directory: "/client"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10

  # Backend dependencies
  - package-ecosystem: "pip"
    directory: "/server"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10
EOF

# Commit and push
git add .github/dependabot.yml
git commit -m "Add Dependabot configuration"
git push
```

## Next Steps After Installation

1. **Test the app** - Trigger workflows or wait for automated actions
2. **Configure notifications** - Set up alerts for app activities
3. **Update documentation** - Document what apps are installed and why
4. **Monitor usage** - Check app activity and adjust configuration as needed

## Resources

- [GitHub Apps Documentation](https://docs.github.com/en/apps)
- [GitHub Marketplace](https://github.com/marketplace)
- [Managing GitHub Apps](https://docs.github.com/en/apps/using-github-apps/installing-your-own-github-app)
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
