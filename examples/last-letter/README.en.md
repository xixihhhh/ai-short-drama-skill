# The Last Letter

![A letter on a rainy platform, its star seal, and a postbox at dawn](../../skills/dramake/assets/examples/last-letter/storyboard.webp)

[Download the eight-second film](../../skills/dramake/assets/examples/last-letter/last-letter.mp4?raw=true) · [Storyboard](../../skills/dramake/assets/examples/last-letter/storyboard.webp?raw=true) · [Chinese SRT](../../skills/dramake/assets/examples/last-letter/last-letter.zh.srt?raw=true) · [English SRT](../../skills/dramake/assets/examples/last-letter/last-letter.en.srt?raw=true) · [中文](README.md)

After the last train leaves, a star in the sealing wax gives the sender away. The three stills were AI-generated for this example. FFmpeg synthesizes the station ambience and two bell tones. The captions are separate, editable files. The master is 540 × 960 at 24 fps, with hard cuts at 2.500 and 5.000 seconds.

### Check the edit

From the repository root, enter the packaged skill. This check needs Python and ffprobe. The example includes the scene list detected from the finished film.

```sh
cd skills/dramake
d=assets/examples/last-letter
python3 scripts/check_export.py "$d/last-letter.mp4" --layout portrait --require-audio \
  --srt "$d/last-letter.en.srt" --scene-list "$d/scenes.csv" --edit-timeline "$d/edit-timeline.csv"
```

The report should show three cues and two matching hard cuts. In a copy of the edit timeline, change E01’s `timeline_out_s` and E02’s `timeline_in_s` from 2.5 to 3. The check should report a missing cut at 3.000 seconds and an unexpected one at 2.500 seconds.

For another export, generate the scene list from that file with [PySceneDetect](https://www.scenedetect.com/docs/latest/cli.html). These commands were tested with 0.7.3. Choose a fresh output directory.

```sh
scenedetect -i "$d/last-letter.mp4" -o scene-review detect-content list-scenes -f scenes.csv
python3 scripts/check_export.py "$d/last-letter.mp4" --scene-list scene-review/scenes.csv \
  --edit-timeline "$d/edit-timeline.csv"
```

Cuts can differ by up to 100 ms by default. Set `--cut-tolerance-ms` to change this. The check matches hard cuts on the main video track and allows detector hits within paired dissolves. Flashes and low-contrast cuts can affect detection, so review flagged times in the film. Open the MP4 and either SRT in HotClip or a subtitle editor to keep working with the original cue times.

In OpenCut v0.3.0, choose **Captions → Import** and select an SRT to continue styling it. Its parser read all three cues from both HotClip exports and retained the start times of 0, 2.5 and 5 seconds. [OpenCut subtitle import](https://github.com/OpenCut-app/OpenCut/blob/v0.3.0/apps/web/src/components/editor/panels/assets/views/captions.tsx)
