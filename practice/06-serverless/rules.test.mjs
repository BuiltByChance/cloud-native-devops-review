import { readFile } from "node:fs/promises";
import { initializeTestEnvironment, assertSucceeds, assertFails } from "@firebase/rules-unit-testing";
import { doc, getDoc, setDoc, deleteDoc, updateDoc, setLogLevel } from "firebase/firestore";
import assert from "node:assert/strict";

setLogLevel("silent");
const env = await initializeTestEnvironment({
  projectId: "demo-reader-lab",
  firestore: {
    host: "127.0.0.1", port: 8428, rules: await readFile("firestore.rules", "utf8")
  }
});
try {
  const path = "readers/alice/saved/17";
  const alice = doc(env.authenticatedContext("alice").firestore(), path);
  const bob = doc(env.authenticatedContext("bob").firestore(), path);
  const guest = doc(env.unauthenticatedContext().firestore(), path);
  await assertSucceeds(setDoc(alice, {title:"Blue Sea", done:false}));
  await assertSucceeds(updateDoc(alice, {done:true}));
  await assertFails(updateDoc(alice, {done:"true"}));
  await assertFails(updateDoc(alice, {role:"manager"}));
  await assertFails(getDoc(guest));
  await assertFails(getDoc(bob));
  await assertFails(deleteDoc(bob));
  const snap = await assertSucceeds(getDoc(alice));
  assert.deepEqual(snap.data(), {title:"Blue Sea", done:true});
  await assertSucceeds(deleteDoc(alice));
  console.log("owner write/update/read/delete OK, invalid fields and foreign access denied");
} finally {
  await env.cleanup();
}
