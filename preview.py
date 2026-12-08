"""Show a local Windows Hello infrared camera preview."""
import argparse
import sys
import time

TITLE = "ThinkPad IR preview (Esc to quit)"


def nonnegative(text):
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("group must be a nonnegative integer")
    return value


def preview(cv2, whircam, group=None, *, clock=time.monotonic):
    """Display camera frames only; return after Escape or window closure."""
    with whircam.IRCam(group=group, format_output="gray") as camera:
        cv2.namedWindow(TITLE, cv2.WINDOW_NORMAL)
        try:
            last_frame = clock()
            while True:
                ready, frame = camera.read()
                if ready and frame is not None:
                    cv2.imshow(TITLE, frame)
                    last_frame = clock()
                if cv2.waitKey(15) & 0xFF == 27:
                    return
                try:
                    visible = cv2.getWindowProperty(TITLE, cv2.WND_PROP_VISIBLE)
                except cv2.error:
                    # Some GUI backends remove the window as soon as it closes.
                    return
                if visible < 1:
                    return
                if clock() - last_frame >= 10:
                    raise RuntimeError("No infrared frames received for ten seconds.")
        finally:
            try:
                cv2.destroyWindow(TITLE)
            except cv2.error:
                pass


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", type=nonnegative, help="IR camera group index (default: automatic)")
    args = parser.parse_args(argv)
    if sys.platform != "win32":
        print("This viewer needs Windows and a compatible infrared camera.", file=sys.stderr)
        return 1
    try:
        import cv2
        import whircam
    except ImportError:
        print("Cannot import camera packages. Install requirements.txt in this Python environment.", file=sys.stderr)
        return 1
    try:
        preview(cv2, whircam, args.group)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"Unable to preview the IR camera: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
