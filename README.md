# sonar_cube_exporter
A script to crawl and save to disk a SonarCube project scan report (Hotspots and Issues) using Selenium. The saved report can be shared with team members that do not have an access to the SonarCube portal. 

The script brings up a FireFox window with your main SonarCube page and waits for you to fill in the login information.

Once Selenium detects a presense of a user menu, it clicks through Hotspots and Issues, visiting each tab of each hotspot and issue and saving a screenshot of the page to disk as both an image and as a raw html.


