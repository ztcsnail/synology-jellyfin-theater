#!/usr/bin/env python3
"""Initialize Jellyfin Movies, Shows, and Music libraries with zh/CN metadata on Synology NAS."""

import argparse
import os
import re
from pathlib import Path


def make_options_xml(media_path: str, type_options_xml: str) -> str:
    return f"""<?xml version="1.0" encoding="utf-8"?>
<LibraryOptions xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">
  <Enabled>true</Enabled>
  <EnablePhotos>true</EnablePhotos>
  <EnableRealtimeMonitor>true</EnableRealtimeMonitor>
  <EnableLUFSScan>true</EnableLUFSScan>
  <EnableChapterImageExtraction>false</EnableChapterImageExtraction>
  <ExtractChapterImagesDuringLibraryScan>false</ExtractChapterImagesDuringLibraryScan>
  <EnableTrickplayImageExtraction>false</EnableTrickplayImageExtraction>
  <ExtractTrickplayImagesDuringLibraryScan>false</ExtractTrickplayImagesDuringLibraryScan>
  <PathInfos>
    <MediaPathInfo>
      <Path>{media_path}</Path>
    </MediaPathInfo>
  </PathInfos>
  <SaveLocalMetadata>false</SaveLocalMetadata>
  <PreferredMetadataLanguage>zh</PreferredMetadataLanguage>
  <MetadataCountryCode>CN</MetadataCountryCode>
  <SeasonZeroDisplayName>Specials</SeasonZeroDisplayName>
  <AutomaticallyAddToCollection>false</AutomaticallyAddToCollection>
  <AllowEmbeddedSubtitles>AllowAll</AllowEmbeddedSubtitles>
  <TypeOptions>
{type_options_xml}
  </TypeOptions>
</LibraryOptions>
"""


MOVIE_TYPES = """    <TypeOptions>
      <Type>Movie</Type>
      <MetadataFetchers><string>TheMovieDb</string></MetadataFetchers>
      <MetadataFetcherOrder><string>TheMovieDb</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheMovieDb</string><string>Screen Grabber</string></ImageFetchers>
      <ImageFetcherOrder><string>TheMovieDb</string><string>Screen Grabber</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>"""

SHOW_TYPES = """    <TypeOptions>
      <Type>Series</Type>
      <MetadataFetchers><string>TheMovieDb</string></MetadataFetchers>
      <MetadataFetcherOrder><string>TheMovieDb</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheMovieDb</string></ImageFetchers>
      <ImageFetcherOrder><string>TheMovieDb</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>
    <TypeOptions>
      <Type>Season</Type>
      <MetadataFetchers><string>TheMovieDb</string></MetadataFetchers>
      <MetadataFetcherOrder><string>TheMovieDb</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheMovieDb</string></ImageFetchers>
      <ImageFetcherOrder><string>TheMovieDb</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>
    <TypeOptions>
      <Type>Episode</Type>
      <MetadataFetchers><string>TheMovieDb</string></MetadataFetchers>
      <MetadataFetcherOrder><string>TheMovieDb</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheMovieDb</string><string>Screen Grabber</string></ImageFetchers>
      <ImageFetcherOrder><string>TheMovieDb</string><string>Screen Grabber</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>"""

MUSIC_TYPES = """    <TypeOptions>
      <Type>MusicAlbum</Type>
      <MetadataFetchers><string>MusicBrainz</string><string>TheAudioDB</string></MetadataFetchers>
      <MetadataFetcherOrder><string>MusicBrainz</string><string>TheAudioDB</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheAudioDB</string></ImageFetchers>
      <ImageFetcherOrder><string>TheAudioDB</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>
    <TypeOptions>
      <Type>MusicArtist</Type>
      <MetadataFetchers><string>MusicBrainz</string><string>TheAudioDB</string></MetadataFetchers>
      <MetadataFetcherOrder><string>MusicBrainz</string><string>TheAudioDB</string></MetadataFetcherOrder>
      <ImageFetchers><string>TheAudioDB</string></ImageFetchers>
      <ImageFetcherOrder><string>TheAudioDB</string></ImageFetcherOrder>
      <ImageOptions />
    </TypeOptions>"""


def write_library(root: Path, name: str, collection_marker: str, mblink_name: str, media_path: str, types_xml: str):
    lib_dir = root / name
    lib_dir.mkdir(parents=True, exist_ok=True)
    (lib_dir / collection_marker).write_text("", encoding="utf-8")
    (lib_dir / mblink_name).write_text(media_path, encoding="utf-8")
    (lib_dir / "options.xml").write_text(make_options_xml(media_path, types_xml), encoding="utf-8")


def set_server_name(system_xml: Path, server_name: str):
    if not system_xml.exists():
        return
    content = system_xml.read_text(encoding="utf-8")
    if "<ServerName />" in content:
        content = content.replace("<ServerName />", f"<ServerName>{server_name}</ServerName>", 1)
    else:
        content = re.sub(r"<ServerName>.*?</ServerName>", f"<ServerName>{server_name}</ServerName>", content, count=1)
    system_xml.write_text(content, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Initialize Jellyfin libraries on Synology NAS.")
    parser.add_argument("--config-dir", default="/volume1/docker/jellyfin/config", help="Jellyfin config directory")
    parser.add_argument("--server-name", default="NAS影院", help="Custom Jellyfin server name")
    args = parser.parse_args()

    config_dir = Path(args.config_dir)
    root = config_dir / "root" / "default"

    write_library(root, "Movies", "movies.collection", "movies.mblink", "/media/Movies", MOVIE_TYPES)
    write_library(root, "Shows", "tvshows.collection", "tv.mblink", "/media/TV", SHOW_TYPES)
    write_library(root, "Music", "music.collection", "music.mblink", "/music", MUSIC_TYPES)
    set_server_name(config_dir / "config" / "system.xml", args.server_name)
    print(f"Initialized Movies, Shows, Music libraries and server name '{args.server_name}'.")


if __name__ == "__main__":
    main()
