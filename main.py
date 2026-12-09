import math as mt

import numpy as np
import parselmouth as pm
import pronouncing as pc
import soundfile as sf
import torch
import torchaudio as ta

# NOTE: current imported modules:
# numpy: alternative to python default lists, great for large datas
# torch, torchaudio: numpy but in tensors, for AI/neural networks in general
# soundfile: converts sound files into numpy array datas
# pronouncing: converts text to phonemes
# parselmouth: praat in python, for analyzing pitch and amplitude

SECONDS = 0.05


def mergeCrossfade(s1Data, s1Samplerate, s2Data, s2Samplerate):
	"""
	Merges two audio and crossfade them for SECONDS seconds each
	"""

	# ndim = number of dimentions
	if s1Data.ndim == 1:
		s1Data = np.column_stack([s1Data, s1Data])
	if s2Data.ndim == 1:
		s2Data = np.column_stack([s2Data, s2Data])

	assert s1Samplerate == s2Samplerate

	fadeIndex = mt.floor(s1Samplerate * SECONDS)  # assert above
	fadeIndex = min(fadeIndex, len(s1Data), len(s2Data))
	fadeIn = np.linspace(0.0, 1.0, fadeIndex)
	fadeIn = np.column_stack([fadeIn, fadeIn])
	fadeOut = np.linspace(1.0, 0.0, fadeIndex)
	fadeOut = np.column_stack([fadeOut, fadeOut])

	s3Data = np.concatenate(
		[
			s1Data[:-fadeIndex],
			s1Data[-fadeIndex:] * fadeOut + s2Data[:fadeIndex] * fadeIn,
			s2Data[fadeIndex:],
		]
	)

	s3Samplerate = s1Samplerate

	return s3Data, s3Samplerate


def getPhones(samples):
	"""
	Use getPhones() to attach a sample with a set of phonemes
	"""
	sentencePhones = []
	for sample in samples:
		for word in sample.split():
			word = word.strip('.,!?;:"')
			wordPhones = pc.phones_for_word(word)
			if wordPhones:
				sentencePhones.extend(wordPhones[0].split())
			else:
				print(word, "is not in dictionary")
	return sentencePhones


def getPitch(snd):
	"""
	Use getPitch() to attach a sample with median pitch
	"""
	pitch = snd.to_pitch()
	freqs = pitch.selected_array["frequency"]
	voicedFreqs = freqs[freqs > 0]
	medianFreq = np.median(voicedFreqs)
	return medianFreq


sndNormal = pm.Sound("assets/samples/sniper/sniper_taunts20.mp3")
sndScoped = pm.Sound("assets/samples/sniper/sniper_taunts42.mp3")

print("Normal Pitch ", getPitch(sndNormal))
print("Scoped Pitch ", getPitch(sndScoped))
print("Normal Amplitude ", np.median(sndNormal.to_intensity().values))
print("Scoped Amplitude ", np.median(sndScoped.to_intensity().values))

# sf.read variables can be separated with *sf.read

outputData, outputSamplerate = mergeCrossfade(
	*sf.read("assets/samples/spy/Spy_stabtaunt15.wav"),
	*sf.read("assets/samples/spy/Spy_taunts09.wav"),
)

getPhones(
	[
		"I am going to hack you up like cordwood.",
		"Just lay your weapons down and walk away.",
	]
)

data, samplerate = sf.read("assets/samples/spy/Spy_taunts09.wav", dtype="float32")

waveform = torch.from_numpy(data)
if waveform.ndim != 1:
	waveform = waveform.mean(dim=1)

waveform = ta.functional.resample(waveform, orig_freq=samplerate, new_freq=16000)
print(waveform.shape)
