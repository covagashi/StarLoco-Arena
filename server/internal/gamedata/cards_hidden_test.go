package gamedata

import (
	"math/rand"
	"testing"
	"testing/fstest"

	"github.com/StarLoco/arena-2.70/content"
)

// TestHiddenCards (S55c): a hidden card is still a card (Get), but nothing
// offers it: not the Card Master's set, not the token bazaar, not the draws.
func TestHiddenCards(t *testing.T) {
	c := NewCards(
		&CoachCard{ID: 1, CardSet: 5, Value: 10, Price: map[uint8]int32{1: 10}, ObtainableInDraw: true},
		&CoachCard{ID: 2, CardSet: 5, Value: 10, Price: map[uint8]int32{1: 10}, ObtainableInDraw: true},
	)
	c.SetHidden([]int32{2})
	if c.Get(2) == nil || !c.Hidden(2) || c.Hidden(1) {
		t.Fatal("hidden card 2 is not hidden, or not a card any more")
	}
	if got := c.CardsInSet(5); len(got) != 1 || got[0] != 1 {
		t.Fatalf("set 5 offers %v, want [1]", got)
	}
	if got := c.Priced(); len(got) != 1 || got[0] != 1 {
		t.Fatalf("priced %v, want [1]", got)
	}
	d := NewDrawTable(c, rand.New(rand.NewSource(1)))
	for b := range d.buckets {
		for _, id := range d.buckets[b] {
			if id == 2 {
				t.Fatal("the draw table holds hidden card 2")
			}
		}
	}

	// hidden.json naming a card that does not exist is an error
	fsys := fstest.MapFS{
		"coach/set_001.json": {Data: []byte(`[{"ID":7}]`)},
		"sets.json":          {Data: []byte(`[]`)},
		"fighter.json":       {Data: []byte(`[]`)},
		"events.json":        {Data: []byte(`[]`)},
		"hidden.json":        {Data: []byte(`{"_doc":"x","cards":[8]}`)},
	}
	if _, err := LoadCardContent(fsys); err == nil {
		t.Fatal("hidden.json naming an unknown card loaded")
	}
	fsys["hidden.json"] = &fstest.MapFile{Data: []byte(`{"_doc":"x","cards":[7]}`)}
	cc, err := LoadCardContent(fsys)
	if err != nil {
		t.Fatal(err)
	}
	if !cc.Cards.Hidden(7) {
		t.Fatal("card 7 not hidden")
	}
}

// TestShippedHiddenCards: the shipped content hides the 98 garments the demo
// does not show, and every one is still a card.
func TestShippedHiddenCards(t *testing.T) {
	cc, err := LoadCardContent(content.Cards)
	if err != nil {
		t.Fatal(err)
	}
	n := 0
	for id := range cc.Cards.All() {
		if cc.Cards.Hidden(id) {
			n++
		}
	}
	if n != 98 {
		t.Fatalf("%d hidden cards, want the 98 garments outside the demo", n)
	}
}
