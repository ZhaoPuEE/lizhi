import type { SongInfo } from '@/types';
import { useEffect } from 'react';
import type { ReactJkMusicPlayerInstance } from 'react-jinke-music-player';

interface MenuBarWindow extends Window {
  webkit?: {
    messageHandlers?: {
      lizhiMenuBar?: { postMessage: (state: object) => void };
    };
  };
}

const commandEvent = 'lizhi:menu-bar-command';
const events = [
  'play',
  'playing',
  'pause',
  'waiting',
  'canplay',
  'seeking',
  'seeked',
  'loadedmetadata',
  'durationchange',
  'ratechange',
  'emptied',
  'ended',
  'error',
];

export function useMenuBarPlayer(
  audio: ReactJkMusicPlayerInstance | null,
  song: SongInfo | undefined,
  queueSize: number,
) {
  useEffect(() => {
    if (window.location.protocol !== 'tauri:') return;
    const readyEvent = 'lizhi:menu-bar-ready';
    let disconnect: (() => void) | undefined;
    function connect() {
      const handler = (window as MenuBarWindow).webkit?.messageHandlers
        ?.lizhiMenuBar;
      if (!handler || disconnect) return;

      const track = song ? new URL(song.url, document.baseURI).href : '';
      const cover = song?.cover
        ? new URL(song.cover, document.baseURI).href
        : '';
      let previous = '';
      const publish = (event?: Event) => {
        const matchesTrack = !!audio && !!track && audio.currentSrc === track;
        const canPlay = !!audio && !!track && queueSize > 0;
        const playing = canPlay && !audio.paused && !audio.ended;
        const buffering = playing && (audio.seeking || audio.readyState < 3);
        const state = {
          track: canPlay ? track : '',
          title: canPlay ? song?.name : '',
          album: canPlay ? song?.artist.replace(/^专辑-/, '') : '',
          cover: canPlay ? cover : '',
          queueSize,
          playing,
          buffering,
          position: matchesTrack ? audio.currentTime : 0,
          duration:
            matchesTrack && Number.isFinite(audio.duration)
              ? audio.duration
              : 0,
          rate: playing && !buffering ? audio.playbackRate : 0,
        };
        const serialized = JSON.stringify(state);
        if (serialized !== previous || event?.type === commandEvent) {
          handler.postMessage(state);
          previous = serialized;
        }
      };

      const onCommand = (event: Event) => {
        const {
          action,
          position,
          track: target,
        } = (event as CustomEvent).detail;
        if (action === 'snapshot') {
          publish(event);
          return;
        }
        if (!audio || !track || !queueSize) return;
        switch (action) {
          case 'toggle':
            audio.togglePlay?.();
            break;
          case 'previous':
            if (queueSize > 1) audio.playPrev?.();
            break;
          case 'next':
            if (queueSize > 1) audio.playNext?.();
            break;
          case 'seek':
            if (
              target === track &&
              audio.currentSrc === track &&
              Number.isFinite(position) &&
              Number.isFinite(audio.duration)
            ) {
              audio.currentTime = Math.max(
                0,
                Math.min(audio.duration, position),
              );
            }
            break;
        }
      };

      publish();
      window.addEventListener(commandEvent, onCommand);
      events.forEach((event) => audio?.addEventListener(event, publish));
      disconnect = () => {
        window.removeEventListener(commandEvent, onCommand);
        events.forEach((event) => audio?.removeEventListener(event, publish));
      };
    }
    connect();
    if (!disconnect)
      window.addEventListener(readyEvent, connect, { once: true });
    return () => {
      window.removeEventListener(readyEvent, connect);
      disconnect?.();
    };
  }, [audio, song, queueSize]);
}
