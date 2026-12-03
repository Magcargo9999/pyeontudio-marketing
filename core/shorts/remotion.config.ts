import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("png");
Config.setOverwriteOutput(true);
// 작업 공간에서는 remotion.media에 못 가므로 Playwright가 깔아 둔 Chromium을 쓴다
Config.setBrowserExecutable(process.env.REMOTION_CHROME ?? "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome");
