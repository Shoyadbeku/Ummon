// Every piece of third-party media used in the film, with the on-screen label.
// Reports (CSV/MD) are generated from this file by scripts/make-reports.mjs.

export type Source = {
  id: string;
  file: string; // path under public/
  type: 'video' | 'photo';
  label: string; // on-screen attribution
  subject: string; // who / what it shows
  title: string;
  author: string;
  date: string;
  url: string; // original page
  platform: string;
  license: string;
  basis: string; // legal basis for use
  authenticity: string; // how we verified it shows what we say
  originalIn?: number; // seconds into the original video
  duration?: number;
};

const IA = 'Internet Archive';
const learning = {
  title: 'Learning and Behavior: What Makes Us Human (CBS “Conquest”)',
  author: 'Carousel Films, Inc. / CBS News',
  date: '1959',
  url: 'https://archive.org/details/bf-skinner-learning-and-behavior-1959',
  platform: IA,
  license: 'Copyright status not confirmed (1959 programme; no licence on the archive page)',
  basis:
    'Fair use / fair dealing: short excerpt (≤6 s) used to document and comment on Skinner’s own experiment; not decorative; attributed',
};
const btip = {
  title: 'Behavior Theory in Practice, Part II',
  author: 'Ellen P. Reese / Prentice-Hall, Meredith Publishing Co.',
  date: '1965–1966',
  url: 'https://archive.org/details/behaviortheoryinpractice2',
  platform: IA,
  license: 'Copyright © 1965 Meredith Publishing Co. (shown in film title card); no licence on archive page',
  basis:
    'Fair use / fair dealing: short excerpt (≤6 s) for commentary and education on reinforcement schedules; attributed',
};
const orcon = {
  title: 'B.F. Skinner – Project Orcon',
  author: 'Naval Research Laboratory (U.S.)',
  date: '1942–1944',
  url: 'https://archive.org/details/bf-skinner-project-orcon',
  platform: IA,
  license: 'Public domain (work of the U.S. federal government, 17 U.S.C. §105)',
  basis: 'Public domain; attributed',
};

const v = (
  id: string,
  base: typeof learning,
  label: string,
  subject: string,
  originalIn: number,
  duration: number,
  authenticity: string,
): Source => ({id, file: `footage/${id}.mp4`, type: 'video', label, subject, originalIn, duration, authenticity, ...base});

export const SOURCES: Record<string, Source> = Object.fromEntries(
  [
    v('L_pigeon_box', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Skinner’s pigeon in the experimental box', 140, 5,
      'Same scene in which the narrator introduces “Dr. B. F. Skinner, professor of psychology at Harvard” (01:55 in the programme)'),
    v('L_skinner_intro', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'B. F. Skinner at his pigeon apparatus', 115, 6,
      'Narration at this exact moment: “This is Dr. B. F. Skinner, professor of psychology at Harvard.”'),
    v('L_skinner_box', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'B. F. Skinner demonstrating the pigeon box', 128, 6,
      'Continuation of the introduced Skinner segment; Skinner speaks: “I’m getting ready to demonstrate a fundamental principle of behavior.”'),
    v('L_pigeon_walk', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Pigeon in Skinner’s box', 240, 5,
      'Skinner’s demonstration in the same programme'),
    v('L_skinner_close', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'B. F. Skinner (close-up)', 300, 6,
      'Skinner answering the interviewer about reinforcement in human behaviour (audio of the programme)'),
    v('L_pigeon_peck1', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Pigeon pecking in operant chamber', 450, 5,
      'Laboratory demonstration within the Skinner/Herrnstein programme'),
    v('L_pigeon_peck2', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Pigeon pecking the response key', 480, 5,
      'Laboratory demonstration within the Skinner/Herrnstein programme'),
    v('L_counter', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Cumulative response recorder', 489, 5,
      'Recorder used in the same laboratory demonstration'),
    v('L_skinner_talk', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'B. F. Skinner in his laboratory', 560, 6,
      'Skinner, identified earlier in the programme, explaining his experiment'),
    v('L_pigeon_peck3', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Pigeon pecking rapidly', 660, 6,
      'Laboratory demonstration within the Skinner/Herrnstein programme'),
    v('L_pigeon_peck4', learning, 'Arxiv: CBS “Conquest”, 1959 · Internet Archive', 'Pigeon at the response key', 715, 5,
      'Laboratory demonstration within the Skinner/Herrnstein programme'),
    v('B_pigeon_cumrec', btip, 'Arxiv: “Behavior Theory in Practice”, 1966 · Internet Archive', 'Pigeon in a Skinner box with cumulative recorder', 884, 6,
      'Film narration at this point explains intermittent reinforcement schedules'),
    v('B_slot', btip, 'Arxiv: “Behavior Theory in Practice”, 1966 · Internet Archive', 'Slot machine used as example of variable-ratio reinforcement', 929, 6,
      'Film narration over this shot: “Human behavior is also maintained in strength on a variable ratio schedule.”'),
    v('B_skinner_color', btip, 'Arxiv: “Behavior Theory in Practice”, 1966 · Internet Archive', 'B. F. Skinner (colour, 1960s)', 1116, 6,
      'Narration immediately before: “B. F. Skinner has developed a program… Dr. Skinner explains why.”'),
    v('O_title', orcon, 'Arxiv: U.S. Naval Research Laboratory · Internet Archive', 'Project ORCON title card', 0, 3.5,
      'Original title card of the NRL film on Skinner’s pigeon project'),
    v('O_pigeon_hand', orcon, 'Arxiv: U.S. Naval Research Laboratory · Internet Archive', 'Pigeon from Skinner’s Project Pigeon/ORCON', 5, 5,
      'Original NRL film documenting Skinner’s project'),
    v('O_pigeon_peck', orcon, 'Arxiv: U.S. Naval Research Laboratory · Internet Archive', 'ORCON pigeon pecking a target', 41, 6,
      'Original NRL film documenting Skinner’s project'),
    v('O_screen_peck', orcon, 'Arxiv: U.S. Naval Research Laboratory · Internet Archive', 'ORCON pigeon pecking a projected target', 97, 6,
      'Original NRL film documenting Skinner’s project'),
  ].map((s) => [s.id, s]),
);

const photo = (s: Omit<Source, 'type'>): Source => ({...s, type: 'photo'});
const add = (s: Source) => (SOURCES[s.id] = s);

add(photo({
  id: 'skinner_1950', file: 'photos/skinner_1950.jpg', label: 'Foto: “Silly rabbit”, CC BY 3.0 · Wikimedia Commons',
  subject: 'B. F. Skinner at Harvard, c. 1950', title: 'B.F. Skinner at Harvard circa 1950', author: 'Silly rabbit', date: 'c. 1950',
  url: 'https://commons.wikimedia.org/wiki/File:B.F._Skinner_at_Harvard_circa_1950.jpg', platform: 'Wikimedia Commons',
  license: 'CC BY 3.0', basis: 'Licence permits reuse with attribution', authenticity: 'Used on Skinner’s Wikipedia article; matches his appearance in the 1959 CBS film',
}));
add(photo({
  id: 'lv_highsmith1', file: 'photos/lv_highsmith1.jpg', label: 'Foto: Carol M. Highsmith · Library of Congress (public domain)',
  subject: 'Casino interior, Las Vegas (Tropicana)', title: 'Casino interior, Las Vegas, Nevada (LCCN 2011636108)', author: 'Carol M. Highsmith', date: '1980–2006',
  url: 'https://commons.wikimedia.org/wiki/File:Casino_interior,_Las_Vegas,_Nevada_LCCN2011636108.tif', platform: 'Library of Congress / Wikimedia Commons',
  license: 'Public domain (Highsmith Archive donation, no known restrictions)', basis: 'Public domain', authenticity: 'Library of Congress catalogue record, titled “Casino interior, Las Vegas, Nevada”',
}));
add(photo({
  id: 'lv_highsmith2', file: 'photos/lv_highsmith2.jpg', label: 'Foto: Carol M. Highsmith · Library of Congress (public domain)',
  subject: 'Slot machines, Las Vegas casino', title: 'Casino interior, Las Vegas, Nevada (LCCN 2011636120)', author: 'Carol M. Highsmith', date: '1980–2006',
  url: 'https://commons.wikimedia.org/wiki/File:Casino_interior,_Las_Vegas,_Nevada_LCCN2011636120.tif', platform: 'Library of Congress / Wikimedia Commons',
  license: 'Public domain (Highsmith Archive donation, no known restrictions)', basis: 'Public domain', authenticity: 'Library of Congress catalogue record, titled “Casino interior, Las Vegas, Nevada”',
}));
add(photo({
  id: 'lv_oyo_slots', file: 'photos/lv_oyo_slots.jpg', label: 'Foto: Marek Ślusarczyk (Tupungato), CC BY 3.0 · Wikimedia Commons',
  subject: 'Casino floor, OYO (ex-Hooters) Casino, Las Vegas, 2014', title: 'Las Vegas OYO Hotel and Casino – slot games casino floor', author: 'Marek Ślusarczyk', date: '2014-04-13',
  url: 'https://commons.wikimedia.org/wiki/File:07_Las_Vegas_OYO_Hotel_and_Casino,_formerly_known_as_Hooters_Casino_Las_Vegas_-_slot_games_casino_floor.JPG', platform: 'Wikimedia Commons',
  license: 'CC BY 3.0', basis: 'Licence permits reuse with attribution', authenticity: 'Photographer’s own work, file description names the casino and city',
}));
add(photo({
  id: 'lv_sls', file: 'photos/lv_sls.jpg', label: 'Foto: Ken Lund, CC BY-SA 2.0 · Wikimedia Commons',
  subject: 'Casino interior, SLS Las Vegas, 2014', title: 'Casino interior at SLS Las Vegas', author: 'Ken Lund', date: '2014-10-03',
  url: 'https://commons.wikimedia.org/wiki/File:Casino_interior_at_SLS_Las_Vegas.jpg', platform: 'Wikimedia Commons (from Flickr)',
  license: 'CC BY-SA 2.0', basis: 'Licence permits reuse with attribution (share-alike)', authenticity: 'Flickr original by the photographer, captioned with the casino name',
}));
add(photo({
  id: 'mc_casino', file: 'photos/mc_casino.jpg', label: 'Foto: Photochrom, 1890-yillar · Library of Congress (public domain)',
  subject: 'Monte Carlo Casino, Monaco', title: 'Monte Carlo Casino, Monaco (Riviera)', author: 'Detroit Publishing Co. / Photochrom Print Collection', date: '1890–1900',
  url: 'https://commons.wikimedia.org/wiki/File:Monte_Carlo_Casino,_Monaco_(Riviera)-LCCN2002707976.jpg', platform: 'Library of Congress / Wikimedia Commons',
  license: 'Public domain', basis: 'Public domain', authenticity: 'Library of Congress catalogue record LCCN 2002707976',
}));
add(photo({
  id: 'mc_gambling_room', file: 'photos/mc_gambling_room.jpg', label: 'Foto: Photochrom, 1890-yillar · Library of Congress (public domain)',
  subject: 'Gambling room, Monte Carlo Casino', title: 'The new gambling room, Monte Carlo, Riviera', author: 'Detroit Publishing Co. / Photochrom Print Collection', date: '1890–1900',
  url: 'https://commons.wikimedia.org/wiki/File:The_new_gambling_room,_Monte_Carlo,_Riviera-LCCN2001699313.jpg', platform: 'Library of Congress / Wikimedia Commons',
  license: 'Public domain', basis: 'Public domain', authenticity: 'Library of Congress catalogue record LCCN 2001699313 (pre-dates 1913; shown as the casino, not as the 1913 night)',
}));
add(photo({
  id: 'roulette_table', file: 'photos/roulette_table.jpg', label: 'Foto: Captain-tucker, CC BY-SA 3.0 · Wikimedia Commons',
  subject: 'Roulette table (cruise-ship casino)', title: 'Millennium-9 (roulette table)', author: 'Captain-tucker', date: '2006-06-26',
  url: 'https://commons.wikimedia.org/wiki/File:Millennium-9.JPG', platform: 'Wikimedia Commons',
  license: 'CC BY-SA 3.0', basis: 'Licence permits reuse with attribution (share-alike)', authenticity: 'Photographer’s own work; shows the roulette object itself, not a specific named casino in the narration',
}));
add(photo({
  id: 'chips_stack', file: 'photos/chips_stack.jpg', label: 'Foto: Danny Zumwalt, CC BY-SA 3.0 · Wikimedia Commons',
  subject: 'Casino/poker chips', title: 'Stack of poker chips', author: 'Danny Zumwalt (Dannyzumwalt at English Wikipedia)', date: '2006',
  url: 'https://commons.wikimedia.org/wiki/File:Stack_of_poker_chips.jpg', platform: 'Wikimedia Commons',
  license: 'CC BY-SA 3.0', basis: 'Licence permits reuse with attribution (share-alike)', authenticity: 'Photographer’s own work; shows the object (chips) described in the narration',
}));
add(photo({
  id: 'lv_old_slots', file: 'photos/lv_old_slots.jpg', label: 'Foto: Pierre André Leclercq, CC BY 4.0 · Wikimedia Commons',
  subject: 'Vintage slot machines, Main Street Station Casino, Las Vegas', title: 'Old slot machines from Main Street Station Casino Brewery Hotel, Las Vegas (1)', author: 'Pierre André Leclercq', date: '2016-10-14',
  url: 'https://commons.wikimedia.org/wiki/File:Old_slot_machines_from_Main_Street_Station_Casino_Brewery_Hotel,_Las_Vegas_(1).jpg', platform: 'Wikimedia Commons',
  license: 'CC BY 4.0', basis: 'Licence permits reuse with attribution', authenticity: 'Photographer’s own work; description names the casino and city',
}));
