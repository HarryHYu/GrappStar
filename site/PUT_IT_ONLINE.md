# Put the website online

The website is this folder, `site`. Nothing here goes online by itself. You decide when, and you can take it down again.
The steps below were read in each company's help pages on 24 December 2026. Nobody has tried them with this folder yet. Buttons move, so look around if a name is different.

## Think first

- **Ask your adviser before you do it.** Some competitions have rules about material that is already public. Show them the rules of yours.
- Open `index.html` with a double click and read every page. Is a face, a name, a number plate, a street or a school in a picture? Take it out first.
- The pages must still say that nothing has been fired or tested in soil. When that changes, change the pages.

**What becomes public:** every page, picture and film in this folder, and the paper sheets that open inside the pages. Anybody can save a copy, and search engines may keep one, also after you take the site down.
The project on GitHub is public already. A website only makes it much easier to find.

## Way A: drag the folder (the quick way)

You need the newest folder `site` on your Mac. If your copy of the project has none, open Terminal in the project folder and type `git sparse-checkout add site`, then `git pull origin dart-v1`.
It has about 250 files and 55 MB. Netlify advises to stay under 50 MB: if it refuses, leave out the folder `explore/ar` (9 MB, only the "put it on your table" view).

**Netlify**
1. Make a free account at https://app.netlify.com and stay logged in.
2. Open https://app.netlify.com/drop and drag the whole folder `site` onto it. You get an address that ends in `netlify.app`.
3. New accounts start private, only you see the page. To open it for all: Project configuration > General > Visitor access > Project visibility > Public.
4. Newer version? Open the project and drag the folder onto the field under "Production deploys".

**Cloudflare**
1. Open https://cloudflare.com/drop and drag the folder onto it. You get an address that ends in `workers.dev`. **Anybody with the address can open it at once.**
2. It is gone after an hour, unless you press Claim and make a free account. Good for a quick look on your phone.

Both have a lowest age for an account. Read it when you sign up, and ask a parent if you are under it. To take the site down, delete the project there.

## Way B: GitHub Pages (a few clicks in the browser)

The address will be `https://YOUR-GITHUB-NAME.github.io/PROJECT-NAME/`. So your GitHub name is in it.

1. The button of step 3 only shows when the workflow is on the project's default branch. That is still `main`, the old version. Open the project on GitHub, then Settings > General > Default branch, press the two arrows, choose `dart-v1`, Update. Visitors then also see the new front page first.
2. Settings > Pages > Build and deployment > Source: **GitHub Actions**. Do not press any of the templates it offers.
3. Actions (top row) > "Put the website online" (left) > **Run workflow** > branch `dart-v1` > the green Run workflow.
4. Wait a few minutes for a green tick. Click the run, the address stands in the box. A red cross means that nothing changed online: click it and read the last lines.

"Not allowed to deploy"? Settings > Environments > github-pages, and add the branch `dart-v1`. Newer version? Step 3 again. Take it down: Settings > Pages, the three dots beside "Your site is live at", Unpublish site.
