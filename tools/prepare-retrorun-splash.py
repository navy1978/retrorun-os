#!/usr/bin/env python3
"""Adapt the patched plymouth-lite renderer for the RetroRun boot layout."""
from pathlib import Path
import argparse
import shutil


def prepare(source: Path, assets: Path):
    path = source / 'ply-image.c'
    text = path.read_text()
    start = text.index('static void\nanimate_at_time (')
    end = text.index('\nint\nmain (', start)
    text = text[:start] + '''#include "retrorun-splash.h"

static void
animate_at_time (ply_frame_buffer_t *buffer, ply_image_t *image)
{
  ply_frame_buffer_area_t area;
  ply_frame_buffer_get_size(buffer, &area);
  int portrait = area.width == 320 && area.height == 480;
  long width = portrait ? area.height : area.width;
  long height = portrait ? area.width : area.height;
  struct rr_splash_rect r = rr_splash_layout(width, height,
      ply_image_get_width(image), ply_image_get_height(image));
  if (!r.width || !r.height) return;
  ply_image_t *scaled = ply_image_resize(image, r.width, r.height);
  uint32_t *canvas = calloc(area.width * area.height, sizeof(uint32_t));
  if (!canvas) { ply_image_free(scaled); return; }
  uint32_t *data = ply_image_get_data(scaled);
  for (long y = 0; y < r.height; ++y)
    for (long x = 0; x < r.width; ++x)
      canvas[portrait ? (width - 1 - r.x - x) * area.width + r.y + y :
          (r.y + y) * area.width + r.x + x] =
          rr_splash_white(data[y * r.width + x]);
  /* A full-size canvas also avoids the legacy partial-blit origin bug. */
  ply_frame_buffer_pause_updates(buffer);
  ply_frame_buffer_fill_with_argb32_data(buffer, &area, 0, 0, canvas);
  ply_frame_buffer_unpause_updates(buffer);
  free(canvas);
  ply_image_free(scaled);
}
''' + text[end:]
    stretch = '  image = ply_image_resize(image, buffer->area.width, buffer->area.height);'
    if text.count(stretch) != 1:
        raise ValueError('Unexpected plymouth resize patch; refusing a partial conversion')
    text = text.replace(stretch, '')
    path.write_text(text)
    shutil.copy2(assets / 'retrorun-splash.h', source / 'retrorun-splash.h')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('assets', type=Path)
    args = parser.parse_args()
    prepare(args.source, args.assets)
