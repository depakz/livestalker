const puppeteer = require('puppeteer');

async function searchGoogle(query) {
  const googleBrowser = await puppeteer.launch({
    headless: false,
    slowMo: 50
  });
  const googlePage = await googleBrowser.newPage();
  googlePage.setDefaultNavigationTimeout(120000);
  await googlePage.goto(`https://www.google.com/search?q=${query}`);

  // Please wait for the search results from Google to load.
  await googlePage.waitForSelector('div#main', { timeout: 120000 });

  // extract the titles and links from the google search results,
  const googleResults = await googlePage.evaluate(() => {
    const resultElements = document.querySelectorAll('.g');
    const results = [];
    for (let element of resultElements) {
      const titleElement = element.querySelector('h3');
      const linkElement = element.querySelector('a');
    
      const title = titleElement ? titleElement.innerText : '';
      const link = linkElement ? linkElement.href : '';
      results.push({ title, link });
    }
    return results;
  });

  //await googleBrowser.close();

  return googleResults;
}

module.exports = searchGoogle;
