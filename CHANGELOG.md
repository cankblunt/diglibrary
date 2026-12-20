# Changelog

What changed, grouped by what it means for your files and your screen rather
than by where the code moved. It begins with the changes that make up 1.7.0;
earlier versions are not described here.

## 1.14.0

### Added

- Every album has a plan, whatever its tags hold. An album whose tags lack a word used to be left with nothing to approve; it is now arranged as far as its files go. A year nobody states is left out of the folder's name. A track with no title is named by its file. An artist or an album title that no file carries is read from the folder's name when that name is written `Artist - Album`, and otherwise the folder keeps the name it has while its files are numbered, tagged and given their cover. Nothing is made up for a missing value, the sentence above the plan says what is absent and where each borrowed word came from, and every name can be typed over before anything is written. *Arrange N by tags*, which applies without showing you each album, still takes only an album whose tags make a whole name.

### Changed

- An album no source returned keeps a plan. Scanning an album that had arrived arranged from its own tags replaced that plan with nothing when no source returned a release — the album could not be approved, its names could not be edited, and the plan came back only after the application was reopened. It now keeps the plan its tags make, its card still reads *no match*, and the dialog says the sources were asked and returned nothing. *Arrange by its own tags* is offered in the footer of any album whose files have not been written.
- *no match* is kept between sessions. An album that was searched for and found nowhere came back from a restart as *not scanned*, as though nobody had looked.
- The cover of an album no source returned is written when you approve its plan, with its names and tags. It used to be written on its own by *Apply N automatic*, because that album had no plan to carry it; that still happens for an album a source answered for whose plan cannot be applied.

### Fixed

- An album you moved to another folder while the application was closed is drawn where it is. The application followed it and recorded the new folder, and the card went on saying the album was *not where it was* until its dialog was opened.
- Picking a release that its source can no longer serve leaves the album as it was and says so. It used to take the album's plan away.

## 1.13.3

### Fixed

- Dropping album folders onto the window works as it did. The translucent target that reads *Drop album folders here to add them* stopped appearing, and once it was up it could stay there with nothing on screen to take it away — the window went on looking as though it were waiting for a drop that had already happened. It was raised and lowered by counting the moments a drag enters and leaves the window, and those come in pairs only when the platform sends both; one unmatched arrival left the count above zero for the rest of that window's life, so the target stayed up and no later drag could raise it again. A drag that has gone quiet now lowers it, and dropping clears the count outright.
- The window asks for the sleeves of the cards you can actually see. It asked for every card on the shelf instead, and a sleeve that was not already in the window was answered by reading that whole album back off the disk and writing what it found — so arriving at the Library sent thousands of reads and writes at the database at once, which is what made the window feel slow for a minute afterwards, made a drop take seconds to be noticed, and filled the log with albums that could not be read because the database was busy with the others. A sleeve is now answered without writing anything, and on a library of a few thousand albums the shelf asks for a handful of them rather than all of them.
- The list of Finder tags offered when you plan an album names every album this application knows about, so the tags you have used are there the moment the window opens. It read only the albums this session had already opened, and since an album you organized earlier is no longer read back at start-up, the list could come up with few of your tags in it or none at all, and then fill in later as you opened albums.
- An album you filed into a new folder inside a place this application knows is followed there. It is looked for by what its audio weighs, and a folder that holds nothing but one album is weighed through the album inside it — so the album was found and then refused, because it was being looked for exactly at the folder that had been weighed rather than anywhere inside it. The album's own audio still decides which folder is its, and a folder another album is recorded under is still never the answer.
- Measuring key and tempo again works on an album that is organized. The gesture answered that those albums were not on the shelf, for albums that were on it: it looked for them among the albums opened in this session, which an organized album is not until something asks for it.
- The example the name composer previews against is there as soon as you open Settings. It was chosen from the albums opened in this session, so a window that had just come up had none to choose from and the panel said no example was available — the arrangement could still be composed, but nothing showed what it would name.

## 1.13.2

### Fixed

- Opening the Library is quick again, and stays quick. Every album you had already organized was read back off the disk at start-up so that its pairing could be worked out afresh — a badge no view of the shelf draws for an organized album — which held the *Reading your library* banner up for minutes on a large library, and left every later redraw of the shelf rebuilding the same albums, so the window went on feeling slow long after the banner had gone. Those albums are still looked at: a folder that moved is still followed, and what each file weighs is still written down, which is what keeps an album you renamed yourself findable. What no longer happens is the part that cost. Measured on a library of a few thousand albums, the banner falls from about two minutes to under twenty seconds, and a redraw of the shelf — which every gesture ends with — from about six seconds to under a fifth of one. An album you open is read back exactly as before.
- An album on the shelf is named from the first moment the way its own card names it. The shelf drew the title and the artist as the catalogue published them, while the album's card writes them in this application's own spelling, so on a large library more than a quarter of the cards changed their name a couple of minutes after the window opened — and where the two spellings differ, the folder on your disk usually carries the second one already. Two entries in the card's menu were wrong for as long as that lasted, as well: *Reject* was offered on an album already organized, which it refuses, and *View on …* was missing from an album that had a page to open.
- `brew install diglibrary` works again. The formula borrowed the numpy build Homebrew keeps, and Homebrew builds that package only for the interpreters it currently ships; when that set moved on, the formula went on naming an interpreter the build no longer had, and the install refused before it started. It carries its own numpy now, so nothing about it depends on a choice made elsewhere. If you installed through Homebrew earlier and the command began failing on a missing module, reinstalling it repairs that: nothing in your library or your settings is touched either way, and the `pipx` route was never affected.
- A Homebrew install no longer downloads a compiler and a maths library it never uses — a little over 200 MB less to fetch, and around four times that less on disk.

## 1.13.1

### Fixed

- A file is named `[Lossy]` only where its own audio was measured and found to have been lossy before it arrived. An album's verdict used to name every file in it, so an album the rule convicted on the typical track of it accused the clean tracks beside them too — and an album whose every track measured clean could be accused on all of them at once, with the flag lit beside every name in its dialog.
- A folder names every quality it holds, so an album with lossless tracks among its lossy-origin ones reads `[FLAC, Lossy]` however few the lossless ones are, and reads `[Lossy]` only where every one of its files was found to be lossy. The lossless tracks of such an album keep their own names as well.
- An album is called lossy on the Quality screen only where most of its own files were measured and found to have been lossy before they arrived. Three readings decide it — how steeply a file falls at the top, how dark its top band is, and where it stops holding audio — and each was taken as the album's own median, so all three could cross while no single file of the album crossed them together. Each file goes on reporting what its own audio measured, and a word of yours still outranks the measurement: an album whose tracks you marked lossy is called lossy, whatever the readings say.
- Nothing is renamed by any of these: an album already organized keeps the names on your disk until you plan it again.
- *Arrange by its own tags* reads the year your folder name states in any form a folder is named in, not only `Album (1972)` or a year ending the name. An album whose files carry an artist, a title and a track title but no year — a live recording, usually — could not be arranged at all when its folder was named `Artist - 1972 - Album`, and the refusal said no file held a year while the folder name said it twice. A year belonging to a date, to a designator such as `(Ed. 1993)`, or to a phrase such as `2001 Odyssey` is still not read as the album's year, and where a folder states its year in this app's own form, that one answers.

## 1.13.0

### Added

- *Treat as a compilation*, under the folder name in an album's dialog, for an album the catalogue credits to an artist and you file as a compilation — a tribute credited to the artist it honours, a split, a DJ mix. The folder then starts with your compilation label instead of an artist, each track's artist goes into its file name, the album artist is written as Various Artists, and each track keeps its own artist. *Not a compilation*, in the same place, takes it back. It is offered where the catalogue does not already call the album a compilation and something says its tracks are not all one artist's: the files credit different artists, or the catalogue credits a track to somebody other than the album's artist.

### Changed

- A release Discogs prints in two scripts is written in Latin letters where it has them. A title given as `original = translation` keeps the side in Latin letters, and an artist entered once per script is named once, by the Latin spelling. Two titles in two Latin-script languages are both kept, as before, and a name with no Latin spelling stays as the catalogue wrote it. The lines a Discogs search answers with are named the same way, so the one you pick says what picking it writes. An album already organized keeps its names until you plan it again; planning it again is enough, and it does not need to be identified again.
- An artist MusicBrainz files under a name in another script is written in Latin letters where MusicBrainz has a spelling to give: the one that release prints, and otherwise the name MusicBrainz lists for the artist in English. An artist with neither keeps the name as it is, and nothing is transliterated. Titles are unchanged. Files tagged in the original script are still recognised as that artist's. An album already organized keeps its names until it is identified again.
- On an album credited to an artist, a track somebody else leads is named with its whole credit before the title, the way a compilation names a track: `01. Other Artist - Title`. A track the album's artist leads goes on naming its guests as `(feat. …)` after the title, and a track with no credit of its own is named as before. The tags are unchanged — they already held every artist of the track. An album already organized keeps its names until it is planned again.

### Fixed

- Planning an organized album again offers *Keep yours* where it did before the plan was applied. Once applied, every file carried the catalogue's spelling, so the offer compared the catalogue with itself and never appeared again, and a title the catalogue misspells could only be put right by typing it. The spelling the file had is read from the record of what was written over it.
- An album whose catalogue entry prints each title in two languages is now recognised. A file holding one of the two spellings was compared against both at once and agreed with neither, so the album got no plan, even with the release's address pasted in. The same holds for an artist the catalogue names in one script and the sleeve in another.
- An album arranged from its own tags is no longer called a compilation because each track's artist is written as the album's artist followed by a guest in a single value. Such a track is the album artist's, and its guest goes into the file name as `(feat. …)`.
- An album whose files credit different artists is no longer planned from the first catalogue that answers when that catalogue names no artist for any track. The next catalogue is asked as well, and when both recognise the album the one that says who performs each track is the one used. An album whose files all credit the same artist is identified exactly as before.
- Where the catalogue names no artist for a track and the album's files credit different artists, each file keeps the artist it already has instead of being given the album's. A file that credits the album's own artist, in whatever spelling, still gets the catalogue's spelling, and an album whose files all carry one artist is written as before.
- An album is no longer searched for under a name only one of its files carries. What the album's own tags say is read as the album's answer where more than half of its files say the same thing, so a folder of loose tracks — where almost every file names a different artist and only a few name an album at all — is searched for by its folder's name instead of by whichever file came first. An album whose files agree with each other is unaffected, and nothing already on your shelf changes.
- The shelf no longer puts a record's name over an album when that record is only a proposal this application was not confident enough to apply on its own and nobody has approved. The folder's own name is shown instead, beside the badge that already says the album is waiting for you, and the album's dialog goes on naming the proposal with its confidence and its reason — which is where the decision is made. A name already written to your files is shown as before, whatever the confidence behind it was, and so is a record you chose yourself. The same now holds on the mixing screen, which was naming such an album by the proposal.

## 1.12.1

### Fixed

- Putting a copy of the database back keeps the database it found, always. Restoring twice inside one second used to give both of them the same name — the second restore moved the database it found over the one the first restore had set aside, which is the one you started with, and nothing said so. Each restore now keeps what it displaced under a name of its own, and a restore that cannot find a free name changes nothing at all.
- On a Mac whose language and region are set to something other than UTF-8, the Finder tags offered in the plan left out every tag carried by a file whose path has an accent in it: the list of what you already use is read from Spotlight, and those paths were being read with the wrong character set. They are all offered now.

## 1.12.0

### Added

- A file that declares a sample rate beyond a CD's and was measured to hold nothing at the top of the band that rate leaves room for says so under its name, in plain words: the audio is lossless and nothing audible is missing, only the file is not the high-resolution recording its format promises. The rates and the frequency it stops at are in the tip. Nothing is renamed by it and no folder loses its format bracket.
- *Measure the audio again*, behind the dialog's ⋯, decodes every file of one album and measures it afresh, whatever was measured before. A scan leaves a file alone once it has been measured, so this is how a reading added after an album was scanned reaches it.

### Changed

- The note under a file that is not in its album's format says where the file came from rather than naming its sample rate and bit depth. The formats, what the rest of the album is, and what the fingerprint service answered are in the tip; a verdict nobody listed names no cause at all.

## 1.11.0

### Added

- A file whose sample rate or bit depth is not the one a strict majority of its album shares is marked on its own row, in the plan and in the names an apply gave. From that row every file of the album can be asked of the fingerprint service, and a recording that belongs to none of the releases the other tracks share is called not this album's track and named as the catalogue names it, by the linked recording nearest the file's own length.

### Changed

- A name on an unchanged row of a plan is drawn in the text colour.

### Fixed

- An organized album applied more than once shows every name it was given, followed from before its first apply rather than read off the latest apply that renamed anything. A thing renamed by two applies is one row, from the name it had before the first to the name the last one gave, and something that ends under its first name has no row.
- An album arranged by its own tags whose folder name another folder already carries is refused with the reason stated, instead of being drawn as an album that needs nothing. A name held by a folder gets its own sentence, naming that folder and saying it already exists beside this one.
- Not having been able to ask the fingerprint service is no longer recorded as the service not knowing. A fingerprinter that is found and does not run is treated as absent, and an unreachable service is reported rather than answered empty.
- An album is said to have been recognised by its fingerprint only when the identification came from the audio.

## 1.10.0

### Added

- A track that credits guests beside the album's artist names them in its file name, after the title: `01. Title (feat. A & B).flac`. The tags keep the whole credit, as before, and the credit can be edited on the track. An album already organized receives it only when it is planned again.

### Changed

- An organized album is shown on the shelf and in its dialog under the name of its folder, and the dialog shows the names the last apply gave beside the names they replaced.
- An album identified with confidence and not yet written offers Arrange by its own tags in its dialog.

### Fixed

- An artist's name keeps its own capitals. A second capital at the start of a name, or one beside an accented letter, is no longer lowered as a slip; the words of a title still are.

## 1.9.0

### Added

- An album's plan can set Finder tags on its folder, chosen in the album's dialog from the tags the Finder already has, or created there by typing a name the Finder does not have yet. Reverting the plan takes off only the tags the apply put on.

### Changed

- An artist's name is cased by its own words rather than by the language of the release. An article that opens a name keeps its capital between two credited names and inside a title, a preposition inside a name is lowered, and a semicolon separates two names as `&` does.
- A cover chosen for an album becomes the folder's only cover: writing it sets aside a cover saved under another extension, and reverting brings that one back. An ordinary run leaves both in place.

### Fixed

- A picture carried by albums that share no recording, such as a download site's banner, is no longer taken for a cover, whether for the folder, the files, the Finder icon or the Library card.
- After an apply writes a cover, the card shows that cover instead of the picture the plan had staged before it ran.
- A note typed inside the format brackets of a folder name, as in `[FLAC - 2 missing]`, is kept; only the format label in front of it follows the measurement.
- An album downloaded again after its organized copy left the disk no longer arrives reading `organized` over files nothing has written. It arrives identified, with its history, rating and identification kept; a folder that was only renamed keeps `organized`.
- A card whose folder was deleted shows `not where it was` as soon as a gesture on it finds the folder gone, instead of keeping its last badge until the shelf is read again.

## 1.8.0

### Added

- Collection, a screen for the records on your shelf. A record is added from a
  Discogs link, a barcode or a search, or imported from a list you already keep,
  column by column and rehearsed before anything is written; each one keeps its
  pressing, its condition, and the places and categories you define. Nothing in
  it is priced.
- A search for a record lists each album first with its pressings under it, and every line gives both the album's first year and the pressing's year.
- The collection's columns can be resized by dragging.
- Clicking the cover in an album's dialog opens it at full size, bounded by the window and never past the picture's own pixels.

### Changed

- A folder's bracket gives every lossy format the rate it declares, as it did for MP3: an AAC album reads `[M4A 256]`.
- An MP3 whose audio is coarser than its header says is named by the rate measured, and a folder holding two qualities names the better first: `[MP3 320, MP3 128]`.
- A lossless file that stops at one frequency in a large share of its moments is called a transcode.
- Arranging an album by its own tags also writes its tags and cover, takes a missing year from the folder's name, and credits a compilation as one: two artists as `A & B`, more as `Various Artists`.
- Names arranged from an album's own tags are written in one case too, and a capital slipped inside a word is lowered while a deliberate one is kept.
- An album dropped or opened again while already on the shelf moves to the top with the arrivals and is highlighted.
- A verdict that would rename an album already organized offers to plan it again.
- Reading a folder again says which files joined the album or left it.
- A card shows the album's front cover before any larger picture in its folder.
- The cover cache keeps only the pictures a plan can still write.

### Fixed

- Dropping folders onto a large shelf no longer leaves the window waiting with no answer.
- An album taken off the shelf and dropped again arrives, instead of being called already here.
- A card taken off with the ✕, or a star rating, is no longer undone by a slow read of the shelf.
- A scanned album dropped or opened again keeps its identification instead of reading `Not scanned`.
- An album whose tracks all sit inside a larger one is no longer announced as a second copy.
- A cover waiting to be written is no longer discarded by the cache.
- A track named up to the filesystem's length limit can have its tags and cover written.

## 1.7.0

### Removed

- The player, its queue and the saved playlists. The playlists are removed from
  the database the first time 1.7.0 opens; the copy it takes before any schema
  change still holds them.

### Changed

- Names that come from a catalogue are written in one case.
- The genre tag carries the catalogue's styles before its genres, each in one spelling.
- Nothing is drawn across a spectrogram in Quality.
- Tooltips open sooner on macOS.
- `Plan this album again` opens the album as it was organized, and asks no catalogue.
- Candidates found by a Discogs search show their label and catalogue number.
- A second copy of an album is said the moment it arrives.
- An album you drop or open again from the folder it already lives in is only named.
- You can add folders while a scan is running.
- A cover is chosen from under the picture in the album's own dialog, on any album, and you see the picture before it is written.
- Closing a finished album you asked to plan again puts it back as it was.
- The album you have open in Quality is marked on its row.
- `All N tracks:` and its chips, which decide a whole album at once, are drawn as a control of their own.
- The album's own proof is named once instead of on every track.

### Fixed

- An album arranged from its own tags no longer has its files renamed to each other's names.
- A lossless file made from a low-bitrate MP3 is no longer cleared by one noisy reading.
- The Quality screen says how many readings agreed, and no longer "six of six".
- The benchmark writes its transcoded arms as ordinary 16-bit FLAC files again.
- A file name no longer repeats an aside this application wrote into it.
- Moving an album onto another disk keeps the Finder tags on its folder.
- Confirming a pairing no longer discards a folder name you typed.
- Pairings set aside for another release no longer change what is planned.
- A finished album stays organized when a catalogue has nothing to say.
- Typing a title over a track no longer takes its file away.
- An album you rejected and then approved no longer reads `Rejected`.
- A rejected album stays rejected after the shelf is planned again.
- `Relocate…` onto a folder that already belongs to another album says no.
- A copy of an album you deleted is no longer followed into the folder of the copy you kept.
- Pressing `Approve & apply` twice applies once.
- A title that every file in a folder repeats is no longer read as those files' titles.
- A release naming an edition your files do not name now loses the score the rule states.
- Putting a file at a track number the release already publishes pairs it with that track instead of inserting an extra one.
- A track you added against a release the album no longer carries is now held and reported, like a pairing always was.
