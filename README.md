# URWURI

This project is a static marketing website for URWURI and is ready to publish on GitHub Pages.

## Publish to GitHub Pages

1. Push this folder to a GitHub repository.
2. In GitHub, open the repository.
3. Go to Settings > Pages.
4. Under Source, choose GitHub Actions.
5. The workflow in `.github/workflows/deploy.yml` will deploy the site automatically.

## Notes

- This version is static HTML/CSS/JS and works with GitHub Pages.
- The Flask app in `app.py` is for a full backend version and is not deployed directly on GitHub Pages.
- If needed, you can add a custom domain in the Pages settings.
